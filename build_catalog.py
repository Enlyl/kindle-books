import html
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

SOURCE = Path(r'C:\Users\serge\Desktop\documents')
DATA = Path('data/books.json')
COVERS = Path('covers')
EXTENSIONS = {'.epub', '.pdf', '.mobi', '.azw', '.azw3'}

AUTHORS = {
    'avtorov_Kollektiv': 'Коллектив авторов', 'Azimov_Ayzek': 'Айзек Азимов',
    'Dik_Filip': 'Филип К. Дик', 'Dimitrov_Nikolas': 'Николас Димитров',
    'Djennings_Bert': 'Берт Дженнингс', 'Efremov_Ivan': 'Иван Ефремов',
    'Gamilton_Piter': 'Питер Ф. Гамильтон', 'Gibson_Uilyam': 'Уильям Гибсон',
    'Gromov_Aleksandr': 'Александр Громов', 'Haynlayn_Robert': 'Роберт Хайнлайн',
    'Hedfild_Kris': 'Крис Хэдфилд', 'Holdeman_Djo': 'Джо Холдеман',
    'Kard_Orson': 'Орсон Скотт Кард', 'Kiz_Deniel': 'Дэниел Киз',
    'Klark_Artur': 'Артур Кларк', 'Komuda_Yatsek': 'Яцек Комуда',
    'Lem_Stanislav': 'Станислав Лем', 'Lukyanenko_Sergey': 'Сергей Лукьяненко',
    'Morgan_Richard': 'Ричард Морган', 'Nun_Djeff': 'Джефф Нун',
    'Pratchett_Terri': 'Терри Пратчетт', 'Robinson_Kim': 'Ким Стэнли Робинсон',
    'Rouling_Djoann': 'Джоан Роулинг', 'Saymak_Klifford': 'Клиффорд Саймак',
    'Simmons_Den': 'Дэн Симмонс', 'Sterling_Bryus': 'Брюс Стерлинг',
    'Stivenson_Nil': 'Нил Стивенсон', 'Stross_Charlz': 'Чарльз Стросс',
    'Strugatskie_Arkadiy_i_Boris': 'Аркадий и Борис Стругацкие',
    'Sveterlich_Tom': 'Том Светерлич', 'TSyisin_Lyu': 'Лю Цысинь',
    'Tven_Mark': 'Марк Твен', 'Uindem_Djon': 'Джон Уиндем',
    'Uotts_Piter': 'Питер Уоттс', 'Zamyatin_Evgeniy': 'Евгений Замятин',
    'Pleyt': 'Джон Плейт', 'Pelevin': 'Виктор Пелевин', 'Kastaneda': 'Карлос Кастанеда',
    'Kip_Torn': 'Кип Торн', 'Surdin_V': 'Владимир Сурдин',
}

WORDS = {
    'Akademiya': 'Академия', 'Imperiya': 'Империя', 'Vtoraya': 'Вторая',
    'trilogiya': 'трилогия', 'Sbornik': 'сборник', 'Luchshaya': 'Лучшая',
    'fantastika': 'фантастика', 'veka': 'века', 'Ya': 'Я', 'robot': 'робот',
    'Simulyakryi': 'Симулякры', 'Vspomnit': 'Вспомнить', 'vsyo': 'всё',
    'Diler': 'Дилер', 'realnosti': 'реальности', 'Kibersayd': 'Киберсайд',
    'Ten': 'Тень', 'minuvshego': 'минувшего', 'Zvezdnyie': 'Звёздные',
    'korabli': 'корабли', 'Tumannost': 'Туманность', 'Andromedyi': 'Андромеды',
    'Serdtse': 'Сердце', 'zmei': 'змеи', 'Chas': 'Час', 'Byika': 'Быка',
    'Disfunktsiya': 'Дисфункция', 'Djonni': 'Джонни', 'Mnemonik': 'Мнемоник',
    'Virtualnyiy': 'Виртуальный', 'svet': 'свет', 'Raspoznavanie': 'Распознавание',
    'obrazov': 'образов', 'Dver': 'Дверь', 'v': 'в', 'leto': 'лето',
    'Dvoynaya': 'Двойная', 'zvezda': 'звезда', 'Fraydi': 'Фрайди',
    'Bezdna': 'Бездна', 'Nam': 'Нам', 'jivuschim': 'живущим',
    'Nebesnyiy': 'Небесный', 'fermer': 'фермер', 'Pasyinki': 'Пасынки',
    'vselennoy': 'вселенной', 'Vremya': 'Время', 'dlya': 'для',
    'zvezd': 'звёзд', 'Beskonechnaya': 'Бесконечная', 'voyna': 'война',
    'Govoryaschiy': 'Говорящий', 'ot': 'от', 'Imeni': 'имени',
    'Mertvyih': 'мёртвых', 'TSvetyi': 'Цветы', 'Eldjernona': 'Элджернона',
    'Gorod': 'Город', 'i': 'и', 'Odisseya': 'Одиссея', 'Dva': 'Два',
    'Tri': 'Три', 'Poslednyaya': 'Последняя', 'Svidanie': 'Свидание',
    's': 'с', 'Ramoy': 'Рамой', 'Bes': 'Бес', 'idet': 'идёт',
    'za': 'за', 'mnoy': 'мной', 'Nepobedimyiy': 'Непобедимый',
    'Solyaris': 'Солярис', 'Porog': 'Порог', 'Predel': 'Предел',
    'Zvyozdyi': 'Звёзды', 'holodnyie': 'холодные', 'igrushki': 'игрушки',
    'Chernyiy': 'Чёрный', 'chelovek': 'человек', 'Vidoizmenennyiy': 'Видоизменённый',
    'uglerod': 'углерод', 'Nimformatsiya': 'Нимформация', 'Fint': 'Финт',
    'Narod': 'Народ', 'ili': 'или', 'Kogda-to': 'когда-то', 'myi': 'мы',
    'byili': 'были', 'delfinami': 'дельфинами', 'Opechatki': 'Опечатки',
    'Pehotnaya': 'Пехотная', 'ballada': 'баллада', 'Pravda': 'Правда',
    'Nauka': 'Наука', 'Ploskogo': 'Плоского', 'Mira': 'мира',
    'Globus': 'Глобус', 'Chasyi': 'Часы', 'Darvina': 'Дарвина',
    'Den': 'День', 'Strashnogo': 'Страшного', 'Suda': 'Суда',
    'Marsiane': 'Марсиане', 'Garri': 'Гарри', 'Potter': 'Поттер',
    'Filosofskiy': 'философский', 'kamen': 'камень', 'Taynaya': 'Тайная',
    'komnata': 'комната', 'Uznik': 'Узник', 'Azkabana': 'Азкабана',
    'Kubok': 'Кубок', 'ognya': 'огня', 'Orden': 'Орден', 'Feniksa': 'Феникса',
    'Prints-Polukrovka': 'Принц-полукровка', 'Daryi': 'Дары', 'Smerti': 'Смерти',
    'Kviddich': 'Квиддич', 'drevnosti': 'древности', 'do': 'до', 'nashih': 'наших',
    'dney': 'дней', 'Fantasticheskie': 'Фантастические', 'zveri': 'звери',
    'mesta': 'места', 'ih': 'их', 'obitaniya': 'обитания',
    'Skazki': 'Сказки', 'barda': 'барда', 'Bidlya': 'Бидля',
    'Peresadochnaya': 'Пересадочная', 'stantsiya': 'станция',
    'Polyiy': 'Полый', 'chelovek': 'человек', 'Giperion': 'Гиперион',
    'Shizmatritsa': 'Шизматрица', 'Plyus': 'Плюс', 'Anafem': 'Анафем',
    'Lavina': 'Лавина', 'Almaznyiy': 'Алмазный', 'vek': 'век',
    'Achchelerando': 'Аччелерандо', 'Obitaemyiy': 'Обитаемый',
    'ostrov': 'остров', 'Juk': 'Жук', 'muraveynike': 'муравейнике',
    'Volnyi': 'Волны', 'gasyat': 'гасят', 'veter': 'ветер',
    'Grad': 'Град', 'obrechennyiy': 'обречённый', 'Hromaya': 'Хромая',
    'sudba': 'судьба', 'Vtoroe': 'Второе', 'nashestvie': 'нашествие',
    'marsian': 'марсиан', 'Zavtra': 'Завтра', 'vnov': 'вновь',
    'Epoha': 'Эпоха', 'sverhnovoy': 'сверхновой', 'Sharovaya': 'Шаровая',
    'molniya': 'молния', 'Yanki': 'Янки', 'iz': 'из', 'Konnektikuta': 'Коннектикута',
    'pri': 'при', 'dvore': 'дворе', 'korolya': 'короля', 'Artura': 'Артура',
    'Den': 'День', 'triffidov': 'триффидов', 'Lojnaya': 'Ложная',
    'slepota': 'слепота', 'Myi': 'Мы', 'Filosofskiy': 'философский',
    'DATASCIENCETOKEN': 'Data Science', 'Galaxies': 'Галактики', 'XXI': 'XXI',
    'ABBYY': 'ABBYY', 'Lingvo': 'Lingvo', 'Dictionaries': 'Словари',
    'Dictionary': 'Словарь', 'Russian': 'русский', 'English': 'английский',
    'Cyberpunk': 'Киберпанк', 'Trauma': 'Травма', 'Team': 'Тим',
    'Big': 'Большие', 'City': 'город', 'Dreams': 'мечты',
    'You': 'Ты', 'Have': 'имеешь', 'Word': 'слово', 'Reset': 'Reset',
    'Qualityland': 'Qualityland', 'Sapiens': 'Sapiens', 'Shantaram': 'Шантарам',
}

AUTHOR_PREFIXES = sorted(AUTHORS, key=len, reverse=True)

class TextParser(HTMLParser):
    def __init__(self): super().__init__(); self.parts = []
    def handle_data(self, data):
        text = re.sub(r'\s+', ' ', data).strip()
        if text: self.parts.append(text)

def transliterate(text):
    text = re.sub(r'(?i)data\s+science', 'DATASCIENCETOKEN', text)
    text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
    tokens = re.findall(r"[A-Za-zА-Яа-яЁё0-9]+(?:[-'][A-Za-zА-Яа-яЁё0-9]+)*|[^A-Za-zА-Яа-яЁё0-9]+", text)
    out = []
    for token in tokens:
        if not re.search('[A-Za-z]', token): out.append(token); continue
        raw = token
        if raw in WORDS: out.append(WORDS[raw]); continue
        lower = raw.lower()
        for a,b in [('shch','щ'),('sch','щ'),('yo','ё'),('zh','ж'),('kh','х'),('ts','ц'),('ch','ч'),('sh','ш'),('yu','ю'),('ya','я'),('ye','е')]:
            lower = lower.replace(a,b)
        table = str.maketrans({'a':'а','b':'б','c':'к','d':'д','e':'е','f':'ф','g':'г','h':'х','i':'и','j':'й','k':'к','l':'л','m':'м','n':'н','o':'о','p':'п','q':'к','r':'р','s':'с','t':'т','u':'у','v':'в','w':'в','x':'кс','y':'ы','z':'з'})
        ru = lower.translate(table)
        if raw[:1].isupper(): ru = ru[:1].upper()+ru[1:]
        out.append(ru)
    return ''.join(out).replace('DATASCIENCEPLACEHOLDER','Data Science')

def read_epub(path):
    result = {}
    try:
        with zipfile.ZipFile(path) as z:
            container = ET.fromstring(z.read('META-INF/container.xml'))
            opf_name = container.find('.//{*}rootfile').attrib['full-path']
            root = ET.fromstring(z.read(opf_name))
            metadata = next(x for x in root if x.tag.endswith('metadata'))
            for item in metadata:
                key = item.tag.rsplit('}',1)[-1]
                val = (item.text or '').strip()
                if key in {'title','creator','description','subject'} and val:
                    result.setdefault(key, []).append(val)
            spine = root.find('.//{*}spine')
            manifest = {x.attrib.get('id'):x.attrib.get('href','') for x in root.findall('.//{*}manifest/{*}item')}
            if spine is not None:
                base = Path(opf_name).parent
                for ref in list(spine)[:3]:
                    href = manifest.get(ref.attrib.get('idref'))
                    if not href: continue
                    member = (base / href).as_posix()
                    parser = TextParser(); parser.feed(z.read(member).decode('utf-8','ignore'))
                    result.setdefault('text', []).extend(parser.parts)
    except Exception: pass
    return result

def read_pdf(path):
    result = {}
    try:
        import fitz
        doc = fitz.open(path)
        result['text'] = [doc[i].get_text() for i in range(min(4,len(doc)))]
        result['outline'] = [x[1] for x in doc.get_toc()[:50]]
    except Exception: pass
    return result

def mobi_exth(path):
    """Read unencrypted Palm database EXTH fields (author/subject/title) where present."""
    out = {}
    try:
        raw = path.read_bytes()
        count = int.from_bytes(raw[76:78], 'big')
        if not count: return out
        record = int.from_bytes(raw[78:82], 'big')
        mobi = raw.find(b'MOBI', record, min(len(raw),record+256))
        if mobi < 0: return out
        header_len = int.from_bytes(raw[mobi+4:mobi+8], 'big')
        exth = mobi + header_len
        if raw[exth:exth+4] != b'EXTH': return out
        n = int.from_bytes(raw[exth+8:exth+12], 'big'); pos=exth+12
        keys={100:'creator',101:'publisher',103:'description',104:'description',105:'isbn',106:'subject',503:'title'}
        for _ in range(n):
            kind=int.from_bytes(raw[pos:pos+4],'big'); size=int.from_bytes(raw[pos+4:pos+8],'big')
            if size<8: break
            if kind in keys:
                value=raw[pos+8:pos+size].decode('utf-8','ignore').strip('\0 ')
                if value: out.setdefault(keys[kind],[]).append(value)
            pos += size
    except Exception: pass
    return out

def clean_stem(stem):
    stem = stem.replace('\x00','')
    aliases={
        'вендиг чак книга нещастныих случаев':('Книга несчастных случаев','Чак Вендиг'),
        'вторая жизн уве епуб':('Вторая жизнь Уве','Фредрик Бакман'),
        'йунусбек м. искусство разговариват 10':('Искусство разговаривать: 10 простых правил','М. Йунусбек'),
    }
    if stem.casefold() in aliases:
        return (*aliases[stem.casefold()], '')
    tail_match = re.search(r'([A-Za-z0-9]{8,})$', stem)
    if tail_match:
        tail = tail_match.group(1)
        if re.search('[A-Za-z]',tail) and re.search('[0-9]',tail):
            stem = stem[:tail_match.start()].rstrip(' _-')
    stem = re.sub(r'\.[a4]4$', '', stem, flags=re.I)
    stem = re.sub(r'(?i)\.indd$', '', stem)
    stem = re.sub(r'\s*\([^)]*(?:d rook|drook|typography|типограф)[^)]*\)\s*(?:[-–]\s*\d{4})?$', '', stem, flags=re.I)
    stem = re.sub(r'\s*[-–]\s*\d{4}$', '', stem)
    stem = re.sub(r'\s*\(\d{4}\)$', '', stem)
    stem = re.sub(r'\s+[A-Z0-9]{24,}$', '', stem)
    stem = re.sub(r'\s+[A-Z0-9]{10}$', '', stem)
    series = ''
    m = re.search(r'\[([^\]]+)\]', stem)
    if m:
        series = re.sub(r'#\d+', '', m.group(1)).replace('_',' ').replace('__',' ')
        stem = stem[:m.start()] + stem[m.end():]
    stem = re.sub(r'\s+', ' ', stem.replace('_',' ')).strip(' -\x00')
    author='Автор не указан'
    if stem.lower().startswith('cyberpunk 2077'):
        clean=re.sub(r'\x00','',stem)
        clean=re.sub(r'\s*[-–—]\s*', ': ', clean)
        clean=re.sub(r'\s*\(\d{4}\).*$', '', clean)
        clean=re.sub(r'\s+0?([1-9])\s+RUS$', lambda m: ', том '+m.group(1), clean, flags=re.I)
        return clean.strip(),author,''
    if stem.lower().startswith(('krov-pot-piks','shreyeyer,jason','shreyeyer_jason','shreyeyer','шрейер,джейсон')):
        return 'Кровь, пот и пиксели', 'Джейсон Шрейер', ''
    if stem.lower().startswith('нажми ресет'):
        return 'Нажми Reset. Как игровая индустрия рушит карьеры и даёт второй шанс','Джейсон Шрейер',''
    if stem.lower().startswith('abbyy'):
        stem=re.sub(r'\s*\(Russian Edition\)$','',stem,flags=re.I)
        return transliterate(stem), 'ABBYY', ''
    if stem.lower().startswith('dicionário priberam'):
        return stem, 'Priberam', ''
    for prefix in AUTHOR_PREFIXES:
        p = prefix.replace('_',' ')
        if stem.lower().startswith(p.lower()+' '):
            author=AUTHORS[prefix]
            stem=stem[len(p):].strip(' -_')
            # Some imported names repeat the given name after the surname.
            repeated = author.split()[-1]
            stem=re.sub(r'^'+re.escape(repeated)+r'\s+', '', stem, flags=re.I)
            break
    if author=='Автор не указан':
        parts=re.split(r'\s+[—–-]\s+',stem,maxsplit=1)
        if len(parts)==2 and len(parts[0].split())<=4:
            author=parts[0].strip(); stem=parts[1].strip()
    stem=transliterate(stem)
    stem=re.sub(r'\s+', ' ', stem).strip()
    if stem: stem=stem[0].upper()+stem[1:]
    series=transliterate(series)
    return stem or 'Без названия',author,series

def genres_for(title, author, source_text, subjects, suffix):
    s=(title+' '+author+' '+source_text+' '+' '.join(subjects)).lower()
    b=(title+' '+author+' '+' '.join(subjects)).lower()
    g=[]
    def add(*items):
        for item in items:
            if item not in g: g.append(item)
    nonfiction = any(w in b for w in ['data science','научпоп','космос','вселен','галактик','планет','астроном','космонавт','формул','статистик','математик','словар','руководство','как быть успеш','книга о','наука о данных','искусство разговар','кровь, пот и пиксел','reset. как игровая','атомные привычки','interstellar','наука за кадром','sapiens','история человеч','колесо времени','учение дона хуана','отдельная реальность','путешествие в икстлан','квадратн','dicionário','dictionary','dictionar','lingvo'])
    if nonfiction:
        add('Нон-фикшн')
        if any(w in s for w in ['data science','данных','аналитик','статистик','наука о данных']): add('Data Science и аналитика данных')
        if any(w in s for w in ['космос','вселен','галактик','планет','астроном','космонавт','межпланет','формулы мира']): add('Популярная наука', 'Астрономия и космос')
        if any(w in b for w in ['наука за кадром','интерстеллар']): add('Популярная наука','Астрофизика','Космология')
        if any(w in b for w in ['научные поиски','внеземной жизни']): add('Популярная наука','Астробиология','Поиск внеземной жизни')
        if 'reset' in b and 'игровая индустрия' in b: add('Популярная история','Журналистика','История видеоигр','Бизнес и индустрия игр')
        if any(w in b for w in ['data science','инсайдерская информация','лучшие практики']): add('Data Science и аналитика данных')
        if any(w in s for w in ['руководство','как быть успеш','атомные привычки','искусство разговар','как приобрести']): add('Практическое руководство', 'Саморазвитие')
        if any(w in s for w in ['история человеч','sapiens','кровь, пот и пиксел','игровая индустрия']): add('Популярная история')
        if any(w in s for w in ['кровь, пот и пиксел','игровая индустрия']): add('Журналистика','История видеоигр','Бизнес и индустрия игр')
        if 'sapiens' in s or 'история человеч' in s: add('История','Антропология')
        if 'колесо времени' in s or 'учение дона хуана' in s or 'отдельная реальность' in s or 'путешествие в икстлан' in s: add('Эзотерика и духовные практики')
        if 'словар' in s or 'dicionário' in s or 'dictionary' in s: add('Справочная литература', 'Словарь')
        if 'комикс' in s or 'cyberpunk 2077' in s: add('Комикс', 'Графический роман', 'Научная фантастика', 'Киберпанк')
        return g
    add('Художественная литература')
    if 'сборник' in s or 'stories' in s: add('Сборник рассказов')
    if any(w in s for w in ['triffid','триффид','post-apocal','постапокалип','после конца']): add('Научная фантастика','Постапокалипсис','Роман-катастрофа','Ужасы')
    elif any(w in s for w in ['cyberpunk','киберпанк','гибсон','виртуальный свет','распознавание образов','алмазный век','лавина','видоизменённый углерод','нимформация','аччелерандо']): add('Научная фантастика','Киберпанк','Технотриллер')
    elif any(w in b for w in ['harry potter','гарри поттер','хогварт','quidditch','квиддич','бард','fantastic beasts','фантастические звери','плоского мира','плоский мир','пратчетт','сильмариллион','мать тьма','сказки']):
        add('Фэнтези')
        if any(w in b for w in ['гарри поттер','хогварт','квиддич']) and 'рационального мышления' not in b: add('Подростковое фэнтези','Приключенческий роман','Роман взросления','Магическая школа')
        elif 'пратчетт' in s or 'плоского мира' in s: add('Юмористическое фэнтези','Сатира')
        else: add('Приключенческое фэнтези')
    elif any(w in s for w in ['ужас','horror','ритуал','судные дни','рыбак','скелеты','псоглавц','номер 16','адам невилл','аддам невилл','langan','кабир']): add('Ужасы','Сверхъестественная проза','Психологический триллер')
    elif any(w in b for w in ['азимов','диков','ефремов','гамильтон','гибсон','громов','хайнлайн','холдеман','кард','киз','кларк','лем','лукьяненко','морган','нун','робинсон','саймак','симмонс','стерлинг','стивенсон','строс','стругацк','цысинь','уиндем','уоттс','замятин','science fiction','научная фантастика','анархем','анафем','эпоха сверхновой','шаровая молния','туманность андромеды','космическ','одиссея','солярис','гиперион','академия','робот','фантастика','непобедимый','звёзд','звезд','марсиан','марс','порог','предел','дисфункция','бесконечная война','день триффидов','триффид','обитаемый остров','жук в муравейнике','волны гасят ветер']): add('Научная фантастика')
    if any(w in b for w in ['академия','галактическая империя','психоистория']): add('Космическая опера','Политическая фантастика')
    if any(w in s for w in ['туманность андромеды','час быка','звёздные корабли','звездные корабли']): add('Космическая опера','Утопическая фантастика','Философская фантастика')
    if any(w in b for w in ['робот','я, робот']): add('Роботы и искусственный интеллект','Научно-фантастический детектив')
    if any(w in b for w in ['день триффидов','триффид']): add('Постапокалипсис','Ужасы','Дистопия')
    if any(w in s for w in ['цветы для элджернона']): add('Психологическая фантастика','Социальная драма','Роман взросления')
    if any(w in s for w in ['гиперион']): add('Космическая опера','Эпическая фантастика','Мистерия')
    if any(w in s for w in ['ложная слепота']): add('Твёрдая научная фантастика','Контакт с внеземной цивилизацией','Психологический триллер')
    bibliographic=(title+' '+author+' '+' '.join(subjects)).lower()
    if re.search(r'\bмы\b',bibliographic) or 'евгений замятин' in bibliographic: add('Дистопия','Политическая фантастика','Социальная сатира')
    if any(w in s for w in ['сирены титана','колыбель для кошки','завтрак для чемпионов','мать тьма','курт воннегут']): add('Сатира','Чёрная комедия')
    if any(w in s for w in ['кровь, пот и пиксел','игровая индустрия']): add('Журналистика','История видеоигр','Бизнес и индустрия игр')
    if any(w in s for w in ['страна качества','qualityland']): add('Научная фантастика','Антиутопия','Сатирический роман')
    if any(w in s for w in ['американский психопат']): add('Криминальный роман','Психологический хоррор','Сатира')
    if any(w in s for w in ['тайный сыск царя гороха']): add('Фэнтези','Комедийный детектив','Историческое фэнтези')
    if 'рационального мышления' in b: add('Фэнтези','Фанфик','Рационалистическая фантастика','Философский роман')
    if any(w in s for w in ['time travel','время','завтра вновь','дверь в лето']): add('Путешествия во времени')
    if any(w in b for w in ['война','военный','бесконечная война','обитаемый остров']): add('Военная фантастика')
    if any(w in b for w in ['утопия','андромеды','эпоха сверхновой']): add('Утопия')
    if any(w in bibliographic for w in ['антиутоп','дистоп','видоизменённый углерод']): add('Антиутопия')
    if any(w in b for w in ['триллер','убийств','черный человек','чёрный человек','нимформация','ложная слепота']): add('Триллер')
    if any(w in b for w in ['приключ','путешеств','марс','рама','гара','гиперион','карлос кастанеда']): add('Приключенческий роман')
    if any(w in b for w in ['юмор','пратчетт','янки','пехотная баллада','финт','опечатки']): add('Юмор и сатира')
    if 'сильмариллион' in b: add('Эпическое фэнтези','Мифологическое фэнтези','Высокое фэнтези')
    if 'шантарам' in b: add('Автобиографический роман','Криминальная проза','Приключенческий роман','Социальная драма')
    if 'рационального мышления' in b: add('Фанфик','Рационалистическая фантастика','Философский роман')
    if 'sapiens' in b: add('История','Антропология','Популярная наука','Всемирная история')
    if 'вторая жизнь уве' in b: add('Современная проза','Семейная драма','Трагикомедия','Юмор')
    if 'книга несчастных случаев' in b: add('Ужасы','Сверхъестественный хоррор','Семейная готика','Психологический триллер')
    if 'американский психопат' in b: add('Криминальный роман','Трансгрессивная проза','Психологический хоррор','Сатира')
    if 'бойня номер пять' in b: add('Научная фантастика','Военная проза','Антивоенный роман','Сатира','Чёрная комедия')
    if 'бильярдный шар' in b: add('Научная фантастика','Научно-фантастический рассказ','Философская фантастика')
    if 'колыбель для кошки' in b: add('Научная фантастика','Антиутопия','Сатира','Чёрная комедия')
    if 'мать тьма' in b: add('Историческая проза','Военная проза','Психологический роман','Сатира')
    if 'легенда об уленшпигеле' in b: add('Исторический роман','Приключенческая проза','Плутовской роман','Сатира','Фольклор')
    if 'reset' in b and 'игровая индустрия' in b: add('Журналистика','История видеоигр','Бизнес и индустрия игр','Нон-фикшн')
    if 'отведите меня к вашему лидеру' in b or 'take me to your leader' in b: add('Популярная наука','Астрономия','Научная фантастика','Эссе')
    if 'все эти миры' in b: add('Популярная наука','Астробиология','Поиск внеземной жизни')
    if 'интерстеллар' in b: add('Популярная наука','Астрофизика','Космология')
    if 'симулякры' in b or 'филип к. дик' in b: add('Научная фантастика','Антиутопия','Психологическая фантастика')
    if 'дилер реальности' in b or 'киберсайд' in b: add('Научная фантастика','Киберпанк','Технотриллер','Криминальная фантастика')
    if 'орбита смерти' in b: add('Научная фантастика','Космическая фантастика','Космический триллер','Детектив')
    if 'гаргантюа' in b or 'пантагрюэль' in b: add('Сатира','Плутовской роман','Гротеск','Ренессансная литература')
    if 'жиль блас' in b: add('Плутовской роман','Приключенческая проза','Сатира')
    if 'один счастливый остров' in b: add('Современная проза','Семейная сага','Социальная драма')
    if 'сирены титана' in b or 'колыбель для кошки' in b: add('Научная фантастика')
    if g==['Художественная литература']: add('Роман')
    if suffix.lower()=='.pdf' and any(w in s for w in ['cyberpunk','комикс','trauma team','big city dreams','you have my word']): add('Комикс','Графический роман')
    if any(x in g for x in ['Научная фантастика','Фэнтези','Рационалистическая фантастика']) and 'Фантастика' not in g:
        g.insert(1,'Фантастика')
    return g

def synopsis(title, author, genres, source_text):
    # Use the publisher's embedded annotation when present. Never invent a plot summary.
    annotation = re.sub(r'<[^>]+>', ' ', html.unescape(source_text or ''))
    annotation = re.sub(r'\s+', ' ', annotation).strip()
    if annotation:
        return annotation
    return CURATED_SUMMARIES.get(title.casefold(), 'Краткое описание не найдено.')


CURATED_SUMMARIES = {
    '4. галактики. 2-е издание': 'Обзор современных представлений о галактиках: их открытие, типы и классификация, динамика звёздных систем, строение Млечного Пути, звёздное население, межзвёздная среда, тёмная материя и эволюция галактик.',
    'abbyy lingvo comprehensive russian-english dictionary (russian edition)': 'Электронный русско-английский словарь ABBYY Lingvo для перевода слов и выражений между русским и английским языками. Словарные статьи помогают находить значения и варианты перевода.',
    'abbyy lingvo большой англо-русский словарь': 'Обновлённая версия словаря LingvoUniversal в печатном формате: 83 135 слов и 142 278 значений для перевода с английского на русский.',
    'abbyy lingvo большой толковый словарь русского языка (russian-russian dictionary) (russian edition)': 'Электронный толковый словарь русского языка: объясняет значения слов и помогает разобраться в их употреблении и устойчивых выражениях.',
    'cyberpunk 2077: big city dreams': 'Таша и Мирек — сборщики имплантов, живущие в Найт-Сити. Таша мечтает стать знаменитой преступницей, а Мирек хочет спокойной жизни. Найдя брейнданс о счастливой семье, Мирек начинает искать иной путь, который вступает в конфликт с мечтой Таши.',
    'cyberpunk 2077: trauma team 04 (of 04)': 'Финал комикса о Наде, помощнице парамедика Trauma Team. После гибели прежней команды она участвует в новой спасательной операции и обнаруживает, что цель эвакуации — человек, ответственный за смерть её товарищей.',
    'cyberpunk 2077: you have my word 01 (of 04)': 'Власти проталкивают проект застройки, который вытеснит пожилых жителей исторического квартала, защищаемого бандой Валентино. Трое киберпанков берутся сорвать план; первая часть завязывает операцию и знакомит с её участниками.',
    'cyberpunk 2077: you have my word 02 (of 04)': 'Трое киберпанков продолжают операцию против проекта застройки в квартале Валентино. Участники внедряются в окружение организаторов, а скрытые интересы и личные тайны постепенно выходят наружу.',
    'cyberpunk 2077: you have my word 03 (of 04)': 'Операция против застройки выходит на новый этап: команда пытается раскрыть заговор и остановить выселение жителей. Союзники и противники скрывают собственные мотивы, усложняя план киберпанков.',
    'cyberpunk 2077 trauma team, том 1': 'Надя, помощница боевого медика Trauma Team, остаётся единственной выжившей после провалившейся спасательной операции. Согласившись на новое задание, она узнаёт, что эвакуировать предстоит человека, виновного в гибели её команды.',
    'cyberpunk 2077 trauma team, том 2': 'Надя возвращается к работе в Trauma Team и отправляется на опасную эвакуацию в небоскрёб, где идёт война банд. Цель задания связана с прошлой катастрофой, в которой погибла её команда.',
    'cyberpunk 2077 trauma team, том 3': 'Спасательная операция Нади и Trauma Team продолжается в захваченном бандой небоскрёбе. Чтобы завершить эвакуацию, команде приходится столкнуться с человеком, ответственным за гибель прежних товарищей Нади.',
    'data science. инсайдерская информация для новичков': 'Вводный курс по Data Science для начинающих аналитиков, основанный на программе Колумбийского университета. Авторы объясняют байесовский метод, статистические алгоритмы, финансовое моделирование, рекомендательные системы, визуализацию данных и MapReduce.',
    'data science. лучшие практики': 'Практическое руководство о том, как получать бизнес-ценность от анализа данных. Автор разбирает выбор и декомпозицию метрик, оценку роста, матрицы 2×2, бизнес-кейсы, удержание клиентов, борьбу с мошенничеством и измерение эффекта моделей.',
    'джонни-мнемоник': 'Джонни работает курьером данных: имплант в его мозге хранит секретную информацию, слишком опасную для обычной сети. Когда за грузом начинают охотиться преступники, ему приходится искать помощь и бороться за собственную жизнь.',
    'йунусбек м. искусство разговариват 10': 'Меруерт Жунусбек предлагает десять шагов для уверенной и убедительной речи. Книга учит готовиться к выступлению, выстраивать аргументы, учитывать аудиторию, работать с голосом и превращать монолог в диалог; главы дополнены практическими заданиями.',
    '2010: одиссея два': 'Продолжение «Космической одиссеи 2001 года». Советско-американская экспедиция возвращается к кораблю «Дискавери» у Юпитера, чтобы выяснить судьбу Дэйва Боумена и компьютера HAL, а также разгадать назначение инопланетного монолита.',
    'второе нашествие марсиан': 'Сатирическая повесть в форме дневника обывателя. На фоне вторжения марсиан герой и его окружение продолжают думать о личной выгоде, бытовых заботах и привычном укладе, показывая, как общество приспосабливается к невероятному событию.',
    'бильярдный шар': 'Учёный Джеймс Присс рассказывает о соперничестве с физиком Эдвардом Блумом и о спорном научном открытии, которое меняет понимание движения материи. Бильярдный шар становится наглядной демонстрацией теории — с неожиданными и смертельно опасными последствиями.',
    'как быть успешным в data science': 'Практическое руководство для руководителей команд по работе с данными. Цзикэ Чонг и Юэ Кэти Чанг рассказывают, как выбирать ценные задачи, организовывать проекты, развивать специалистов и строить результативную команду Data Science.',
    'интерстеллар. наука за кадром (миф. научпоп)': 'Кип Торн объясняет научные идеи, лежащие в основе фильма Кристофера Нолана: гравитацию, чёрные дыры, червоточины, пятое измерение и межзвёздные путешествия. Автор показывает, где фильм опирается на физику, а где начинается художественный вымысел.',
    'легенда об уленшпигеле': 'Тиль Уленшпигель и его друг Ламме Гудзак путешествуют по Фландрии, высмеивают власть имущих и участвуют в борьбе против испанского владычества. Роман соединяет приключения, народный юмор и историю о свободе и сопротивлении.',
    'отведите меня к вашему лидеру': 'Нил Деграсс Тайсон рассматривает возможность контакта с внеземной жизнью через физику, астрономию и историю представлений об инопланетянах. Он рассуждает о том, как могли бы выглядеть пришельцы и как человечеству подготовиться к первой встрече.',
    'понятный космос. от кварка до квазара': 'Настольная энциклопедия Владимира Сурдина с развёрнутыми объяснениями терминов и понятий современной астрономии — от элементарных частиц до квазаров. Книга помогает разобраться в устройстве Вселенной и языке, которым её описывает наука.',
    'кровь, пот и пиксели': 'Джейсон Шрейер показывает, как создаются видеоигры, через истории команд, работавших над Uncharted 4, Halo Wars, Destiny и другими проектами. Книга рассказывает о творческих решениях, жёстких сроках, технических проблемах и цене разработки.',
    'искусство разговаривать: 10 простых шагов. как увлекать и убеждать слушателей': 'Меруерт Жунусбек предлагает десять шагов для уверенной и убедительной речи. Книга учит готовиться к выступлению, выстраивать аргументы, учитывать аудиторию, работать с голосом и превращать монолог в диалог; главы дополнены практическими заданиями.',
}

SUMMARY_SOURCES = {
    '4. галактики. 2-е издание': 'https://ast.ru/book/galaktiki-889835/',
    'abbyy lingvo comprehensive russian-english dictionary (russian edition)': 'https://lingvo.ru/english/dictionary/details',
    'abbyy lingvo большой англо-русский словарь': 'https://www.labirint.ru/books/368750/',
    'abbyy lingvo большой толковый словарь русского языка (russian-russian dictionary) (russian edition)': 'https://lingvo.ru/russian/dictionary/details',
    'cyberpunk 2077: big city dreams': 'https://openlibrary.org/works/OL36999675W',
    'cyberpunk 2077: trauma team 04 (of 04)': 'https://openlibrary.org/works/OL21964408W',
    'cyberpunk 2077: you have my word 01 (of 04)': 'https://openlibrary.org/works/OL34990281W',
    'cyberpunk 2077: you have my word 02 (of 04)': 'https://openlibrary.org/works/OL34990281W',
    'cyberpunk 2077: you have my word 03 (of 04)': 'https://openlibrary.org/works/OL34990281W',
    'cyberpunk 2077 trauma team, том 1': 'https://openlibrary.org/works/OL21964408W',
    'cyberpunk 2077 trauma team, том 2': 'https://openlibrary.org/works/OL21964408W',
    'cyberpunk 2077 trauma team, том 3': 'https://openlibrary.org/works/OL21964408W',
    '2010: одиссея два': 'https://openlibrary.org/works/OL17391W',
    'второе нашествие марсиан': 'https://ru.wikipedia.org/wiki/Второе_нашествие_марсиан',
    'бильярдный шар': 'https://en.wikipedia.org/wiki/Billiard_Ball_(short_story)',
    'интерстеллар. наука за кадром (миф. научпоп)': 'https://openlibrary.org/works/OL19993476W',
    'легенда об уленшпигеле': 'https://en.wikipedia.org/wiki/The_Legend_of_Thyl_Ulenspiegel_and_Lamme_Goedzak',
    'отведите меня к вашему лидеру': 'https://openlibrary.org/works/OL45397248W',
    'понятный космос. от кварка до квазара': 'https://books.google.com/books?id=ZQMrEAAAQBAJ',
    'кровь, пот и пиксели': 'https://openlibrary.org/works/OL19721368W',
}

SUPPLEMENTAL_BOOKS = [
    {
        'title': 'Замок', 'author': 'Франц Кафка', 'formats': [],
        'genres': ['Художественная литература', 'Роман', 'Модернизм', 'Экзистенциальная проза', 'Абсурдистская проза'],
        'summary': 'Землемер К. приезжает в деревню, рассчитывая приступить к работе в Замке. Но чиновники недоступны, распоряжения противоречат друг другу, а местные жители живут по непостижимым правилам. Попытки добиться признания и попасть в Замок превращаются в бесконечное ожидание.',
        'summarySource': 'https://en.wikipedia.org/wiki/The_Castle_(novel)',
    },
    {
        'title': 'Превращение', 'author': 'Франц Кафка', 'formats': [],
        'genres': ['Художественная литература', 'Повесть', 'Модернизм', 'Экзистенциальная проза', 'Абсурдистская проза'],
        'summary': 'Коммивояжёр Грегор Замза однажды просыпается и обнаруживает, что превратился в огромное насекомое. Он больше не может содержать семью, а близкие постепенно отдаляются от него. Повесть исследует отчуждение, чувство долга и то, как меняется отношение к человеку, утратившему привычную роль.',
        'summarySource': 'https://en.wikipedia.org/wiki/The_Metamorphosis',
    },
    {
        'title': 'Процесс', 'author': 'Франц Кафка', 'formats': [],
        'genres': ['Художественная литература', 'Роман', 'Модернизм', 'Экзистенциальная проза', 'Абсурдистская проза', 'Психологическая проза'],
        'summary': 'Банковского служащего Йозефа К. арестовывают, но не сообщают, в чём его обвиняют. Продолжая обычную жизнь, он пытается разобраться в устройстве суда и добиться ясности, однако сталкивается с запутанной системой, где правила и виновность остаются неясными.',
        'summarySource': 'https://en.wikipedia.org/wiki/The_Trial',
    },
]

PALETTES=[('#101d2c','#234862','#e8b86f'),('#261f32','#6e3448','#e5b16f'),('#142925','#2c685e','#e2c988'),('#201b27','#514269','#d9a6a0'),('#22242c','#9a573c','#ecc98a'),('#172338','#354f88','#8ce0d0'),('#2b2022','#6e4635','#e3b793'),('#172b3b','#3f6d83','#d4d8bd'),('#30253c','#754c77','#f0ce72'),('#1c2730','#4f5550','#b8cc9c')]

def svg_cover(book,index):
    genres=' '.join(book['genres']).lower(); s=(book['title']+' '+genres).lower()
    if book['author']=='Франц Кафка': theme='kafka'
    elif any(x in s for x in ['ужас','хоррор','ритуал','триффид','рыбак','скелет','тём']): theme='horror'
    elif any(x in s for x in ['data science','данных','наука','астроном','космос','вселен','научпоп','формул','статистик']): theme='science'
    elif any(x in s for x in ['кибер','cyberpunk','техно','робот','искусственный интеллект','сеть','виртуал']): theme='cyber'
    elif any(x in s for x in ['фэнтези','магическ','поттер','дракон','волшеб','пратчетт','сказк']): theme='fantasy'
    elif any(x in s for x in ['фантастик','космическ','звёзд','звезд','планет','марс','академ','галактик','одиссея','солярис']): theme='space'
    elif any(x in s for x in ['роман','история','историческ','путешеств']): theme='classic'
    else: theme='abstract'
    a,b,accent=PALETTES[(index*7+sum(map(ord,book['title'])))%len(PALETTES)]
    seed=sum((i+1)*ord(c) for i,c in enumerate(book['title']))
    x=90+(seed%420); y=210+(seed//7%270); r=46+(seed%90)
    art=''
    if theme=='kafka':
        if book['title']=='Замок':
            art=f'<path d="M45 555 170 445 238 456 286 388 353 421 430 355 555 464V555Z" fill="#111a24" opacity=".92"/><path d="M206 452V265L238 236 270 265V452M346 430V209L378 178 410 209V430M420 363V258L449 230 479 258V413" fill="#101820" stroke="#dfcda4" stroke-opacity=".68" stroke-width="3"/><path d="M219 296h13v20h-13zm37 0h13v20h-13zm105-45h14v24h-14zm40 0h14v24h-14zm32 20h13v20h-13z" fill="{accent}"/><path d="M55 555H545" stroke="#fff" stroke-opacity=".55"/>'
        elif book['title']=='Превращение':
            art=f'<rect x="82" y="180" width="436" height="365" fill="#101820" opacity=".54" stroke="#fff" stroke-opacity=".45"/><path d="M300 180v365M82 365h436M105 205l170 140M495 205 325 345" stroke="#fff" stroke-opacity=".18" stroke-width="3"/><ellipse cx="303" cy="392" rx="118" ry="44" fill="{accent}" opacity=".85" transform="rotate(-18 303 392)"/><circle cx="400" cy="353" r="34" fill="{accent}"/><path d="m280 410-94 72m125-66-23 103m54-116 65 89m-32-124 105-53m-215 73-96-13m151-25-21-105m62 108 66-91m-22 98 112 8" stroke="#111820" stroke-width="12" stroke-linecap="round"/><circle cx="411" cy="345" r="4" fill="#111820"/>'
        else:
            art=f'<path d="M80 555V310Q300 82 520 310V555M145 555V325Q300 170 455 325V555M215 555V350Q300 265 385 350V555" fill="none" stroke="#e7dfca" stroke-opacity=".62" stroke-width="4"/><path d="M45 555H555M115 475H485M180 397H420M252 320H348" stroke="#fff" stroke-opacity=".28"/><circle cx="300" cy="431" r="15" fill="{accent}"/><path d="M300 447v54m-16-25 16 13 16-13m-29 81 13-56 13 56" stroke="#101820" stroke-width="10" stroke-linecap="round"/>'
    elif theme in {'space','science'}:
        art=f'<circle cx="{x}" cy="{y}" r="{r}" fill="{accent}" opacity=".88"/><ellipse cx="{x}" cy="{y}" rx="{r+65}" ry="{max(24,r//3)}" fill="none" stroke="#fff" stroke-opacity=".72" stroke-width="2" transform="rotate(-22 {x} {y})"/><circle cx="{x+150}" cy="{y-90}" r="10" fill="#fff"/><circle cx="{x-175}" cy="{y+105}" r="4" fill="#fff"/>'
        art+=''.join(f'<circle cx="{(seed*i*31)%560+20}" cy="{(seed*i*19)%410+80}" r="{2+i%3}" fill="#fff" opacity=".72"/>' for i in range(1,18))
        if theme=='science': art+=f'<path d="M70 555 Q200 {465+seed%50} 300 535 T530 500" fill="none" stroke="{accent}" stroke-width="3"/><path d="M70 580H530M70 470V580" stroke="#fff" stroke-opacity=".32"/>'
    elif theme=='cyber':
        art='<path d="M55 145H545M55 210H545M55 275H545M55 340H545M55 405H545M55 470H545M55 535H545" stroke="#fff" stroke-opacity=".13"/>'
        for i in range(12):
            xx=55+i*44; hh=70+((seed*(i+3))%240); art+=f'<rect x="{xx}" y="{555-hh}" width="23" height="{hh}" fill="{accent if i%4==1 else b}" opacity=".{5+(i%4)}"/><path d="M{xx+12} {555-hh}v-24h{28 if i%2 else -18}" stroke="{accent}" fill="none" opacity=".8"/>'
        art+=f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{accent}" stroke-width="2" opacity=".9"/>'
    elif theme=='horror':
        art=f'<circle cx="{x+130}" cy="{y-125}" r="{r}" fill="{accent}" opacity=".88"/><path d="M90 550V350L190 260 290 350V550M290 550V390L375 300 470 390V550" fill="#10151c" stroke="#d8d1c2" stroke-width="2"/><path d="M55 550H545M120 550V360m-35 65 35-45 34 45m280 125V280m-40 120 40-75 38 75" stroke="#11151c" stroke-width="12" fill="none"/>'
    elif theme=='fantasy':
        art=f'<circle cx="{x}" cy="{y}" r="{r+30}" fill="none" stroke="{accent}" stroke-width="2" opacity=".6"/><path d="M170 560V360L240 305 310 360V560M310 560V390L380 325 450 390V560" fill="#121827" stroke="{accent}" stroke-width="3"/><path d="M218 560V438Q240 400 262 438V560M358 560V440Q380 403 402 440V560" fill="none" stroke="#f4e6c5" stroke-width="3"/>'
        art+=''.join(f'<path d="M{80+i*34} {250+(i*53+seed)%250}l7-7 7 7-7 7z" fill="{accent}"/>' for i in range(11))
    elif theme=='classic':
        art=f'<circle cx="{x}" cy="{y}" r="{r+45}" fill="{accent}" opacity=".8"/><path d="M45 560 190 365 275 455 365 315 555 560Z" fill="#111a24" opacity=".88"/><path d="M55 560 Q150 510 250 550 T545 525" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="3"/>'
    else:
        art=f'<path d="M300 145 475 260 420 470 180 510 90 300Z" fill="none" stroke="{accent}" stroke-width="2"/><circle cx="300" cy="340" r="105" fill="{b}" opacity=".72"/><path d="M300 205V475M165 340H435M205 245 395 435M395 245 205 435" stroke="#fff" stroke-opacity=".38"/><circle cx="300" cy="340" r="45" fill="{accent}" opacity=".82"/>'
    title=book['title']; words=title.split(); lines=[]; line=''
    for word in words:
        if len(line)+len(word)+1>27 and line: lines.append(line); line=word
        else: line=(line+' '+word).strip()
    if line: lines.append(line)
    lines=lines[:6]
    start=664-(len(lines)-1)*26
    title_svg=''.join(f'<text x="54" y="{start+i*28}" font-size="{26 if len(lines)<3 else 21}" font-weight="600">{html.escape(line)}</text>' for i,line in enumerate(lines))
    author=html.escape(book['author'])
    label=html.escape(book['genres'][1] if len(book['genres'])>1 else book['genres'][0]).upper()
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 840" role="img" aria-label="Обложка «{html.escape(title)}»"><defs><linearGradient id="bg" x2=".9" y2="1"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient><radialGradient id="glow"><stop stop-color="{accent}" stop-opacity=".32"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient></defs><rect width="600" height="840" fill="url(#bg)"/><circle cx="300" cy="355" r="320" fill="url(#glow)"/><path d="M30 30H570V810H30Z" fill="none" stroke="#fff" stroke-opacity=".28"/><text x="54" y="76" fill="{accent}" font-family="Arial,sans-serif" font-size="12" letter-spacing="4">Л И С Т  /  {label[:36]}</text>{art}<path d="M54 610H546" stroke="#fff" stroke-opacity=".48"/>{title_svg}<text x="54" y="790" fill="#fff" fill-opacity=".82" font-family="Arial,sans-serif" font-size="16" letter-spacing="2">{author}</text></svg>'''

def main():
    grouped={}
    for path in sorted(SOURCE.rglob('*'),key=lambda p:p.as_posix().lower()):
        if not path.is_file() or path.suffix.lower() not in EXTENSIONS: continue
        key=path.stem
        grouped.setdefault(key,[]).append(path)
    books=[]
    COVERS.mkdir(exist_ok=True)
    for i,(key,paths) in enumerate(sorted(grouped.items(),key=lambda kv:kv[0].casefold()),1):
        title,author,series=clean_stem(key); formats=sorted({p.suffix[1:].upper() for p in paths})
        subjects=[]; desc=''; snippets=[]; actual_title=''; actual_author=''
        for path in paths:
            meta=read_epub(path) if path.suffix.lower()=='.epub' else read_pdf(path) if path.suffix.lower()=='.pdf' else mobi_exth(path) if path.suffix.lower() in {'.mobi','.azw','.azw3'} else {}
            if not actual_title and meta.get('title'): actual_title=meta['title'][0]
            if not actual_author and meta.get('creator'): actual_author=meta['creator'][0]
            subjects += meta.get('subject',[])
            desc = desc or (meta.get('description') or [''])[0]
            snippets += meta.get('text',[])
        # Use the embedded metadata only when it looks like a real book title/author.
        if actual_title and len(actual_title)<180: title=actual_title.strip()
        if actual_author and len(actual_author)<100: author=actual_author.strip()
        fixed_titles={'йунусбек м. искусство разговариват 10':'Искусство разговаривать: 10 простых шагов. Как увлекать и убеждать слушателей'}
        if title.casefold() in fixed_titles: title=fixed_titles[title.casefold()]
        fixed_authors={'4. галактики. 2-е издание':'Владимир Сурдин','sapiens. краткая история человечества':'Юваль Ной Харари','сильмариллион':'Дж. Р. Р. Толкин','шантарам':'Грегори Дэвид Робертс','сирены титана':'Курт Воннегут','страна качества 2.0':'Марк-Уве Клинг','страна качества. qualityland':'Марк-Уве Клинг','qualityland':'Марк-Уве Клинг','бильярдный шар':'Айзек Азимов','бойня номер пять или крестовый поход детей - курт воннегут':'Курт Воннегут','колыбель для кошки':'Курт Воннегут','мать тьма':'Курт Воннегут','американский психопат':'Брет Истон Эллис','легенда об уленшпигеле':'Шарль Де Костер','понятный космос. от кварка до квазара':'Владимир Сурдин','попов. все формулы мира. как математика объясняет законы природы':'Попов','попов. вселенная. краткий путеводитель по пространству и времени':'Попов','data science. инсайдерская информация для новичков':'Кэти О’Нил, Рэйчел Шатт','data science. лучшие практики':'Дэниел Воган','искусство разговаривать: 10 простых шагов. как увлекать и убеждать слушателей':'Меруерт Жунусбек','как быть успешным в data science':'Цзикэ Чонг, Юэ Кэти Чанг','cyberpunk 2077: big city dreams':'Bartosz Sztybor, Giannis Milonogiannis, Roman Titov','cyberpunk 2077: trauma team 04 (of 04)':'Cullen Bunn','cyberpunk 2077: you have my word 01 (of 04)':'Bartosz Sztybor','cyberpunk 2077: you have my word 02 (of 04)':'Bartosz Sztybor','cyberpunk 2077: you have my word 03 (of 04)':'Bartosz Sztybor','cyberpunk 2077 trauma team, том 1':'Cullen Bunn','cyberpunk 2077 trauma team, том 2':'Cullen Bunn','cyberpunk 2077 trauma team, том 3':'Cullen Bunn'}
        if author=='Автор не указан' and title.casefold() in fixed_authors: author=fixed_authors[title.casefold()]
        if author=='Автор не указан' and title.lower().startswith('кровь, пот и пиксели'): author='Джейсон Шрейер'
        signals=' '.join((desc+' '+' '.join(snippets[:35]))[:4500])
        genres=genres_for(title,author,signals,subjects,paths[0].suffix.lower())
        book={'id':str(i),'title':title,'author':author,'formats':formats,'genres':genres,'genre':genres[0],
              'summary':synopsis(title,author,genres,desc),'reviews':[], 'cover':f'covers/{i}.svg'}
        if title.casefold() in SUMMARY_SOURCES:
            book['summarySource']=SUMMARY_SOURCES[title.casefold()]
        if series: book['series']=series
        books.append(book)
    books.extend(SUPPLEMENTAL_BOOKS)
    # Merge duplicate editions of a title and combine available formats.
    unique={}
    for book in books:
        key=(re.sub(r'\s+',' ',book['title']).strip().casefold(),book['author'].casefold())
        if key in unique:
            unique[key]['formats']=sorted(set(unique[key]['formats']+book['formats']))
        else:
            unique[key]=book
    books=list(unique.values())
    for i,book in enumerate(books,1):
        book['id']=str(i); book['cover']=f'covers/{i}.svg'
        (COVERS/f'{i}.svg').write_text(svg_cover(book,i),encoding='utf-8')
    for stale in COVERS.glob('*.svg'):
        if stale.stem.isdigit() and int(stale.stem)>len(books): stale.unlink()
    DATA.write_text(json.dumps(books,ensure_ascii=False,indent=2),encoding='utf-8')
    print('books',len(books),'formats',dict(Counter(x for b in books for x in b['formats'])),'covers',len(list(COVERS.glob('*.svg'))))

if __name__=='__main__': main()
