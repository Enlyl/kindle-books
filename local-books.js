(() => {
  const STORAGE_KEY = 'leaf-local-books';
  const LEGACY_DATABASE = 'leaf-local-library';
  const addButton = document.querySelector('#add-book-open');
  const addDialog = document.querySelector('#add-book-dialog');
  const form = document.querySelector('#add-book-form');
  const error = document.querySelector('#add-book-error');
  const feedback = document.querySelector('#local-book-feedback');
  const palette = [
    ['#334b45', '#a86548'], ['#293952', '#7f8f9d'], ['#645342', '#c78e60'],
    ['#46465c', '#8d6d77'], ['#334755', '#79928a'], ['#725644', '#bd986b']
  ];
  let localBooks = [];
  let loaded = false;

  function readLegacyBooks() {
    if (!window.indexedDB) return Promise.resolve([]);
    return new Promise(resolve => {
      let request;
      try {
        request = indexedDB.open(LEGACY_DATABASE);
      } catch {
        resolve([]);
        return;
      }
      request.onupgradeneeded = () => request.transaction.abort();
      request.onerror = () => resolve([]);
      request.onsuccess = () => {
        const database = request.result;
        if (!database.objectStoreNames.contains('books')) {
          database.close();
          resolve([]);
          return;
        }
        const transaction = database.transaction('books', 'readonly');
        const booksRequest = transaction.objectStore('books').getAll();
        booksRequest.onsuccess = () => {
          database.close();
          resolve(booksRequest.result);
        };
        booksRequest.onerror = () => {
          database.close();
          resolve([]);
        };
      };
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

  function showFeedback(message) {
    feedback.textContent = message;
    feedback.hidden = !message;
  }

  async function loadLocalBooks() {
    if (loaded) return;
    loaded = true;
    try {
      const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
      if (!Array.isArray(saved)) throw new Error('Invalid local book list');
      const savedIds = new Set(saved.map(book => String(book.id)));
      const previous = await readLegacyBooks();
      const migrated = previous
        .filter(book => !savedIds.has(String(book.id)))
        .map(book => {
          const metadata = { ...book };
          delete metadata.localFiles;
          return { ...metadata, formats: [], local: true, summary: metadata.summary || '\u0410\u043d\u043d\u043e\u0442\u0430\u0446\u0438\u044f \u043d\u0435 \u0434\u043e\u0431\u0430\u0432\u043b\u0435\u043d\u0430.' };
        });
      localBooks = [...saved, ...migrated];
      if (migrated.length) localStorage.setItem(STORAGE_KEY, JSON.stringify(localBooks));
      books.push(...localBooks);
      books.sort((a, b) => a.title.localeCompare(b.title, 'ru'));
      refreshCatalog();
      addButton.disabled = false;
    } catch {
      addButton.disabled = true;
      showFeedback('\u041d\u0435 \u0443\u0434\u0430\u043b\u043e\u0441\u044c \u043f\u0440\u043e\u0447\u0438\u0442\u0430\u0442\u044c localStorage. \u041f\u0440\u043e\u0432\u0435\u0440\u044c\u0442\u0435 \u043d\u0430\u0441\u0442\u0440\u043e\u0439\u043a\u0438 \u0431\u0440\u0430\u0443\u0437\u0435\u0440\u0430.');
    }
  }

  document.addEventListener('base-library-loaded', loadLocalBooks);
  if (window.baseLibraryReady) loadLocalBooks();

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

  form.addEventListener('submit', event => {
    event.preventDefault();
    error.hidden = true;
    const submit = form.querySelector('[type="submit"]');
    submit.disabled = true;
    submit.textContent = '\u0421\u043e\u0445\u0440\u0430\u043d\u044f\u044e\u2026';
    try {
      const id = 'local-' + (window.crypto && crypto.randomUUID ? crypto.randomUUID() : Date.now() + '-' + Math.random().toString(36).slice(2));
      const genres = [...new Set(document.querySelector('#new-book-genres').value.split(/[,\n\uFF0C]/).map(item => item.trim()).filter(Boolean))];
      const title = document.querySelector('#new-book-title').value.trim();
      const author = document.querySelector('#new-book-author').value.trim();
      const book = {
        id, title, author,
        genre: genres[0] || '\u0425\u0443\u0434\u043e\u0436\u0435\u0441\u0442\u0432\u0435\u043d\u043d\u0430\u044f \u043b\u0438\u0442\u0435\u0440\u0430\u0442\u0443\u0440\u0430',
        genres: genres.length ? genres : ['\u0425\u0443\u0434\u043e\u0436\u0435\u0441\u0442\u0432\u0435\u043d\u043d\u0430\u044f \u043b\u0438\u0442\u0435\u0440\u0430\u0442\u0443\u0440\u0430'],
        formats: [], reviews: [], local: true,
        summary: document.querySelector('#new-book-summary').value.trim() || '\u0410\u043d\u043d\u043e\u0442\u0430\u0446\u0438\u044f \u043d\u0435 \u0434\u043e\u0431\u0430\u0432\u043b\u0435\u043d\u0430.',
        cover: createCover(title, author)
      };
      const nextLocalBooks = [...localBooks, book];
      localStorage.setItem(STORAGE_KEY, JSON.stringify(nextLocalBooks));
      localBooks = nextLocalBooks;
      books.push(book);
      books.sort((a, b) => a.title.localeCompare(b.title, 'ru'));
      genre = '\u0412\u0441\u0435';
      search.value = '';
      closeSuggestions();
      refreshCatalog();
      form.reset();
      addDialog.close();
      showFeedback(`Добавлена карточка «${title}». Она сохранена в localStorage этого браузера.`);
      document.querySelector('#library').scrollIntoView({ behavior: 'smooth', block: 'start' });
    } catch {
      error.textContent = 'Не удалось сохранить карточку. Возможно, localStorage недоступно или заполнено.';
      error.hidden = false;
    } finally {
      submit.disabled = false;
      submit.textContent = '\u0414\u043e\u0431\u0430\u0432\u0438\u0442\u044c \u0432 \u0431\u0438\u0431\u043b\u0438\u043e\u0442\u0435\u043a\u0443';
    }
  });

  document.querySelector('#detail-content').addEventListener('click', event => {
    const remove = event.target.closest('.delete-local-book');
    if (!remove) return;
    const book = localBooks.find(item => item.id === remove.dataset.bookId);
    if (!book || !confirm(`Удалить карточку «${book.title}» из этого браузера?`)) return;
    const remaining = localBooks.filter(item => item !== book);
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(remaining));
    } catch {
      showFeedback('Не удалось удалить карточку из localStorage.');
      return;
    }
    localBooks = remaining;
    books.splice(books.indexOf(book), 1);
    readBookIds.delete(String(book.id));
    try { localStorage.setItem('read-book-ids', JSON.stringify([...readBookIds])); } catch {}
    document.querySelector('#detail').close();
    refreshCatalog();
    showFeedback(`Карточка «${book.title}» удалена из этого браузера.`);
  });
})();
