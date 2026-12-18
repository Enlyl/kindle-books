(() => {
  const addButton = document.querySelector('#add-book-open');
  const addDialog = document.querySelector('#add-book-dialog');
  const form = document.querySelector('#add-book-form');
  const error = document.querySelector('#add-book-error');
  const feedback = document.querySelector('#local-book-feedback');
  const fileInput = document.querySelector('#new-book-files');
  const supportedFormats = new Set(['epub', 'pdf', 'mobi', 'azw', 'azw3']);
  const palette = [
    ['#334b45', '#a86548'], ['#293952', '#7f8f9d'], ['#645342', '#c78e60'],
    ['#46465c', '#8d6d77'], ['#334755', '#79928a'], ['#725644', '#bd986b']
  ];
  let db;
  let loaded = false;

  function openDatabase() {
    if (!window.indexedDB) return Promise.reject(new Error('IndexedDB недоступна'));
    return new Promise((resolve, reject) => {
      const request = indexedDB.open('leaf-local-library', 1);
      request.onupgradeneeded = () => {
        const database = request.result;
        if (!database.objectStoreNames.contains('books')) database.createObjectStore('books', { keyPath: 'id' });
        if (!database.objectStoreNames.contains('files')) database.createObjectStore('files', { keyPath: 'id' });
      };
      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
    });
  }

  const dbReady = openDatabase();
  dbReady.catch(() => {});

  function readAll(storeName) {
    return new Promise((resolve, reject) => {
      const request = db.transaction(storeName, 'readonly').objectStore(storeName).getAll();
      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
    });
  }

  function writeBook(book, files) {
    return new Promise((resolve, reject) => {
      const transaction = db.transaction(['books', 'files'], 'readwrite');
      transaction.objectStore('books').put(book);
      files.forEach((file, index) => {
        const ref = book.localFiles[index];
        transaction.objectStore('files').put({ id: ref.id, name: file.name, blob: file.slice(0, file.size, file.type) });
      });
      transaction.oncomplete = () => resolve();
      transaction.onerror = () => reject(transaction.error);
      transaction.onabort = () => reject(transaction.error || new Error('Сохранение прервано'));
    });
  }

  function refreshCatalog() {
    const missingAuthor = '\u0410\u0432\u0442\u043e\u0440 \u043d\u0435 \u0443\u043a\u0430\u0437\u0430\u043d';
    authors = [...new Set(books.map(book => book.author).filter(author => author && author !== missingAuthor))]
      .sort((a, b) => a.localeCompare(b, 'ru'));
    const genres = ['\u0412\u0441\u0435', ...new Set(books.flatMap(genresOf))];
    if (!genres.includes(genre)) genre = genres[0];
    filters.innerHTML = genres.map(name => `<button class="filter${name === genre ? ' active' : ''}" type="button" aria-pressed="${name === genre}">${esc(name)}</button>`).join('');
    filters.querySelectorAll('button').forEach(button => button.addEventListener('click', () => {
      genre = button.textContent;
      filters.querySelectorAll('button').forEach(item => {
        item.classList.toggle('active', item === button);
        item.setAttribute('aria-pressed', String(item === button));
      });
      render();
    }));
    document.querySelector('#total').textContent = books.length;
    document.querySelector('#stat-books').textContent = books.length;
    render();
  }

  async function loadLocalBooks() {
    if (loaded) return;
    loaded = true;
    try {
      db = await dbReady;
      books.push(...await readAll('books'));
      books.sort((a, b) => a.title.localeCompare(b.title, 'ru'));
      refreshCatalog();
      addButton.disabled = false;
    } catch {
      addButton.disabled = true;
      feedback.textContent = 'Локальное хранилище недоступно в этом браузере.';
      feedback.hidden = false;
    }
  }

  document.addEventListener('base-library-loaded', loadLocalBooks);
  if (window.baseLibraryReady) loadLocalBooks();

  function showFeedback(message) {
    feedback.textContent = message;
    feedback.hidden = !message;
  }

  function xmlEscape(value) {
    return value.replace(/[&<>"']/g, char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&apos;' }[char]));
  }

  function wrapTitle(title) {
    const lines = [];
    let line = '';
    title.split(/\s+/).forEach(word => {
      if (line && (line + ' ' + word).length > 21) {
        lines.push(line);
        line = word;
      } else {
        line = line ? line + ' ' + word : word;
      }
    });
    if (line) lines.push(line);
    if (lines.length > 4) {
      lines.length = 4;
      lines[3] = lines[3].slice(0, 18) + '…';
    }
    return lines;
  }

  function createCover(title, author) {
    const hash = [...title].reduce((total, char) => total + char.charCodeAt(0), 0);
    const [background, accent] = palette[hash % palette.length];
    const titleLines = wrapTitle(title).map((line, index) => `<text x="52" y="${412 + index * 48}" fill="#fff7e7" font-family="Georgia,serif" font-size="39" font-weight="bold">${xmlEscape(line)}</text>`).join('');
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 840"><defs><linearGradient id="paper" x2="1" y2="1"><stop stop-color="${background}"/><stop offset="1" stop-color="${accent}"/></linearGradient></defs><rect width="600" height="840" fill="url(#paper)"/><path d="M0 0h600v330L0 520z" fill="#ffffff" opacity=".07"/><circle cx="438" cy="218" r="122" fill="none" stroke="#fff7e7" stroke-opacity=".25" stroke-width="2"/><path d="M60 660h480" stroke="#fff7e7" stroke-opacity=".5"/><text x="52" y="72" fill="#fff7e7" font-family="Arial,sans-serif" font-size="16" letter-spacing="5">ЛИСТ · МОЯ ПОЛКА</text>${titleLines}<text x="52" y="714" fill="#fff7e7" font-family="Arial,sans-serif" font-size="19" letter-spacing="2">${xmlEscape(author)}</text><text x="52" y="790" fill="#fff7e7" fill-opacity=".75" font-family="Arial,sans-serif" font-size="14" letter-spacing="4">ЛИЧНАЯ БИБЛИОТЕКА</text></svg>`;
    return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
  }

  addButton.addEventListener('click', () => {
    form.reset();
    error.hidden = true;
    error.textContent = '';
    showFeedback('');
    addDialog.showModal();
    document.querySelector('#new-book-title').focus();
  });
  document.querySelector('#add-book-close').addEventListener('click', () => addDialog.close());
  document.querySelector('#add-book-cancel').addEventListener('click', () => addDialog.close());
  addDialog.addEventListener('click', event => {
    if (event.target === addDialog) addDialog.close();
  });

  form.addEventListener('submit', async event => {
    event.preventDefault();
    error.hidden = true;
    const files = [...fileInput.files];
    const invalid = files.find(file => !supportedFormats.has((file.name.split('.').pop() || '').toLowerCase()));
    if (invalid) {
      error.textContent = 'Выберите EPUB, PDF, MOBI, AZW или AZW3.';
      error.hidden = false;
      return;
    }
    const submit = form.querySelector('[type="submit"]');
    submit.disabled = true;
    submit.textContent = '\u0421\u043e\u0445\u0440\u0430\u043d\u044f\u044e\u2026';
    try {
      db = await dbReady;
      const id = 'local-' + (crypto.randomUUID ? crypto.randomUUID() : Date.now() + '-' + Math.random().toString(36).slice(2));
      const localFiles = files.map((file, index) => ({ id: id + '-' + index, name: file.name }));
      const formats = [...new Set(files.map(file => file.name.split('.').pop().toUpperCase()))];
      const genres = [...new Set(document.querySelector('#new-book-genres').value.split(/[,\n\uFF0C]/).map(item => item.trim()).filter(Boolean))];
      const title = document.querySelector('#new-book-title').value.trim();
      const author = document.querySelector('#new-book-author').value.trim();
      const book = {
        id, title, author,
        genres: genres.length ? genres : ['\u0425\u0443\u0434\u043e\u0436\u0435\u0441\u0442\u0432\u0435\u043d\u043d\u0430\u044f \u043b\u0438\u0442\u0435\u0440\u0430\u0442\u0443\u0440\u0430'],
        formats, localFiles, local: true,
        summary: document.querySelector('#new-book-summary').value.trim() || '\u0410\u043d\u043d\u043e\u0442\u0430\u0446\u0438\u044f \u043d\u0435 \u0434\u043e\u0431\u0430\u0432\u043b\u0435\u043d\u0430.',
        cover: createCover(title, author)
      };
      await writeBook(book, files);
      books.push(book);
      books.sort((a, b) => a.title.localeCompare(b.title, 'ru'));
      genre = '\u0412\u0441\u0435';
      search.value = '';
      closeSuggestions();
      refreshCatalog();
      form.reset();
      addDialog.close();
      showFeedback(`Добавлена книга «${title}». Она сохранена в этом браузере.`);
      document.querySelector('#library').scrollIntoView({ behavior: 'smooth', block: 'start' });
    } catch {
      error.textContent = 'Не удалось сохранить книгу. Возможно, в браузере закончилось место.';
      error.hidden = false;
    } finally {
      submit.disabled = false;
      submit.textContent = '\u0414\u043e\u0431\u0430\u0432\u0438\u0442\u044c \u0432 \u0431\u0438\u0431\u043b\u0438\u043e\u0442\u0435\u043a\u0443';
    }
  });

  document.querySelector('#detail-content').addEventListener('click', async event => {
    const download = event.target.closest('.local-file-download');
    if (download) {
      const request = db.transaction('files', 'readonly').objectStore('files').get(download.dataset.localFileId);
      request.onsuccess = () => {
        if (!request.result) return;
        const url = URL.createObjectURL(request.result.blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = request.result.name;
        document.body.append(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(url), 30000);
      };
      return;
    }
    const remove = event.target.closest('.delete-local-book');
    if (!remove) return;
    const detail = document.querySelector('#detail-content');
    const title = detail.querySelector('h2').textContent;
    const card = books.find(book => book.local && book.title === title);
    if (!card || !confirm(`Удалить «${card.title}» и сохранённые файлы из этого браузера?`)) return;
    const transaction = db.transaction(['books', 'files'], 'readwrite');
    transaction.objectStore('books').delete(card.id);
    card.localFiles.forEach(file => transaction.objectStore('files').delete(file.id));
    transaction.oncomplete = () => {
      books.splice(books.indexOf(card), 1);
      readBookIds.delete(String(card.id));
      try { localStorage.setItem('read-book-ids', JSON.stringify([...readBookIds])); } catch {}
      document.querySelector('#detail').close();
      refreshCatalog();
      showFeedback(`Книга «${card.title}» удалена из этой библиотеки.`);
    };
  });
})();
