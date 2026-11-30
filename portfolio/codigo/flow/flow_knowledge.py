import sqlite3
import pathlib
import datetime
import re
import math
import urllib.parse
import json
import threading
import requests

CARPETA_BASE = pathlib.Path.home() / "Flow_Archivos"
CARPETA_BASE.mkdir(exist_ok=True)
DB_PATH = CARPETA_BASE / "flow_knowledge.db"

# ── Semilla Masiva de Conocimiento Offline ──────────────────────────────────────
SEED_KNOWLEDGE = [
    {
        "category": "psicologia",
        "topic": "La Naturaleza de la Tristeza y su Función Adaptativa",
        "keywords": "tristeza emocion funcion adaptacion dolor sentimiento necesidad consuelo",
        "content": "La tristeza no es un defecto ni una debilidad; es una emoción humana fundamental y adaptativa. Nos indica que hemos sufrido una pérdida, una decepción o un cambio importante. Su función es ralentizar nuestro ritmo para permitirnos procesar el dolor, reflexionar y buscar apoyo o consuelo en los demás.",
        "source": "Psicología Clínica y Afectiva"
    },
    {
        "category": "duelo",
        "topic": "Las Etapas del Duelo y la Pérdida de Seres Queridos",
        "keywords": "duelo perdida fallecimiento muerte luto fases negacion ira negociacion depresion aceptacion",
        "content": "El duelo es el proceso natural de adaptación a una pérdida. No es lineal y abarca fases como la negación, la ira, la negociación, la tristeza profunda y la aceptación. Cada persona vive su duelo a su propio ritmo. Es fundamental permitirse sentir sin juzgarse y recordar los momentos hermosos compartidos.",
        "source": "Tanatología y Psicología del Duelo"
    },
    {
        "category": "duelo",
        "topic": "Pérdida y Duelo por una Mascota Querida",
        "keywords": "perro gata gato perro mascota animal fallecio se murio luto dolor familia",
        "content": "La pérdida de una mascota genera un dolor profundo e igual de válido que la pérdida de un ser humano. Las mascotas brindan amor incondicional y presencia constante. Es vital honrar su memoria, llorar sin vergüenza y recordar el amor inmenso y la calidad de vida que le diste a tu compañero animal.",
        "source": "Psicología del Vínculo Humano-Animal"
    },
    {
        "category": "soledad",
        "topic": "Comprender la Soledad Emocional y el Aislamiento",
        "keywords": "soledad solo sola vacio incomprendido aislamiento falta de conexion nadie me entiende",
        "content": "La soledad emocional no depende de cuánta gente nos rodee, sino de sentir que nadie nos comprende verdaderamente o que carecemos de conexiones profundas. Reconocer la soledad es el primer paso. Pequeños actos como expresar el dolor, dedicarse tiempo de calidad a uno mismo y buscar entornos afines ayudan a reconstruir vínculos.",
        "source": "Psicología Social y Relacional"
    },
    {
        "category": "desamor",
        "topic": "Superar la Ruptura Sentimental y el Corazón Roto",
        "keywords": "desamor ruptura ex pareja novio novia corazon roto rechazo desamor tristeza enamoramiento",
        "content": "Una ruptura amorosa activa zonas del cerebro similares al dolor físico. Es natural sentir un vacío gigante y preguntarse qué falló. Para sanar se requiere contacto cero o distancia emocional, procesar el luto de las expectativas no cumplidas y recuperar gradualmente la propia identidad e independencia.",
        "source": "Neurobiología de las Relaciones"
    },
    {
        "category": "burnout",
        "topic": "Agotamiento Emocional, Estrés y Burnout Laboral o Académico",
        "keywords": "estres cansancio agobio agotamiento burnout trabajo estudio carrera presion colapso",
        "content": "El agotamiento emocional surge cuando las exigencias diarias superan nuestros recursos de energía durante mucho tiempo. Los síntomas incluyen fatiga crónica, cinismo y sensación de ineficacia. Es crucial establecer límites firmes, delegar, descansar físicamente y no vincular la valía personal únicamente al rendimiento.",
        "source": "Salud Mental Laboral"
    },
    {
        "category": "ansiedad",
        "topic": "Técnicas de Calma para la Ansiedad y el Sobrepensamiento",
        "keywords": "ansiedad nervios sobrepensar preocupacion angustia ataque de panico calma respiracion",
        "content": "La ansiedad se alimenta de la incertidumbre sobre el futuro y el sobrepensamiento excesivo. Herramientas efectivas: técnica de respiración 4-7-8 (inhalar en 4 seg, retener 7 seg, exhalar en 8 seg), la regla 5-4-3-2-1 para enraizarse en los 5 sentidos del presente y cuestionar los pensamientos catastrofistas.",
        "source": "Terapia Cognitivo-Conductual"
    },
    {
        "category": "deportes",
        "topic": "El Impacto Emocional de las Derrotas Deportivas y la Pasión",
        "keywords": "fútbol futbol argentina seleccion derrota partido equipo frustracion amargura pasion hinchada",
        "content": "El fútbol y los deportes despiertan pasiones profundas que conectan con nuestra identidad, comunidad y pertenencia. Cuando pierde la selección o nuestro equipo amado, es completamente normal experimentar tristeza, amargura e impotencia real. La catarsis compartida y recordar los momentos de gloria ayudan a procesar el trago amargo.",
        "source": "Psicología Deportiva y Social"
    },
    {
        "category": "autoestima",
        "topic": "Superar la Inseguridad y el Síndrome del Impostor",
        "keywords": "inseguridad culpa fallo fracaso inutil no sirvo autoestima sindrome impostor autoduda",
        "content": "El síndrome del impostor hace sentir que nuestros logros son fruto del azar y que seremos descubiertos. Para combatirlo: anotar datos objetivos de nuestros avances, tratar nuestro diálogo interno con la misma empatía que tratarías a tu mejor amigo y recordar que el error forma parte natural del aprendizaje.",
        "source": "Psicología Humanista"
    },
    {
        "category": "filosofia",
        "topic": "El Estoicismo y la Resiliencia ante la Adversidad",
        "keywords": "estoicismo marco aurelio epicteto seneca resiliencia control aceptacion sabiduria",
        "content": "El estoicismo enseña a dividir el mundo en dos partes: lo que depende de nosotros (nuestros pensamientos, acciones y actitud) y lo que no depende de nosotros (las acciones de los demás, el pasado y las circunstancias). Sufrimos no por las cosas que suceden, sino por los juicios que hacemos sobre ellas.",
        "source": "Filosofía Clásica Estoica"
    },
    {
        "category": "filosofia",
        "topic": "El Concepto Japonés Ikigai y el Propósito de Vida",
        "keywords": "ikigai proposito sentido vida vacio existencial motivo levantarse pasion",
        "content": "Ikigai es la intersección entre lo que amas, en lo que eres bueno, lo que el mundo necesita y por lo que te pueden pagar. Cuando el usuario siente vacío existencial, recordar sus pequeñas pasiones cotidianas y el valor de ser útil para otros ayuda a encender nuevamente el propósito vital.",
        "source": "Filosofía y Bienestar Oriental"
    },
    {
        "category": "bienestar",
        "topic": "Hábitos Diarios para la Regulación del Estado de Ánimo",
        "keywords": "habitos salud sueno sol sol caminata diario journaling dopamina serotonina",
        "content": "La biología influye directamente en el estado emocional. Recibir luz solar al despertar ajusta el ritmo circadiano; caminar 15 minutos eleva endorfinas; escribir un diario (journaling) ayuda a estructurar las emociones desordenadas; y mantener la hidratación reduce la irritabilidad fisiológica.",
        "source": "Neurociencia del Bienestar"
    }
]

class SQLiteKnowledgeBase:
    """Base de datos local SQLite masiva para almacenar el conocimiento de Flow."""
    def __init__(self, db_path=DB_PATH):
        self.db_path = str(db_path)
        self._init_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS knowledge (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category TEXT NOT NULL,
                    topic TEXT NOT NULL,
                    content TEXT NOT NULL,
                    keywords TEXT,
                    source TEXT,
                    updated_at TEXT
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sadness_causes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category TEXT NOT NULL,
                    context_snippet TEXT NOT NULL,
                    timestamp TEXT NOT NULL
                )
            """)
            conn.commit()

        self._seed_if_empty()

    def _seed_if_empty(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM knowledge")
            count = cursor.fetchone()[0]
            if count == 0:
                now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                for item in SEED_KNOWLEDGE:
                    cursor.execute("""
                        INSERT INTO knowledge (category, topic, content, keywords, source, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (item["category"], item["topic"], item["content"], item["keywords"], item["source"], now))
                conn.commit()

    def add_knowledge(self, category, topic, content, keywords="", source="Web Search"):
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM knowledge WHERE topic = ?", (topic,))
            row = cursor.fetchone()
            if row:
                cursor.execute("""
                    UPDATE knowledge SET content = ?, keywords = ?, source = ?, updated_at = ? WHERE id = ?
                """, (content, keywords, source, now, row[0]))
            else:
                cursor.execute("""
                    INSERT INTO knowledge (category, topic, content, keywords, source, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (category, topic, content, keywords, source, now))
            conn.commit()

    def add_sadness_cause(self, category, snippet):
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO sadness_causes (category, context_snippet, timestamp)
                VALUES (?, ?, ?)
            """, (category, snippet, now))
            conn.commit()

    def get_sadness_summary(self, limit=10):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT category, context_snippet, timestamp FROM sadness_causes ORDER BY id DESC LIMIT ?", (limit,))
            rows = cursor.fetchall()
            return [{"category": r[0], "snippet": r[1], "timestamp": r[2]} for r in rows]

    def get_stats(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM knowledge")
            total_k = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(DISTINCT category) FROM knowledge")
            cats = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM sadness_causes")
            total_s = cursor.fetchone()[0]
            return {
                "total_articles": total_k,
                "categories": cats,
                "sadness_records": total_s
            }

    def fetch_all(self, limit=300):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT category, topic, content, keywords FROM knowledge LIMIT ?", (limit,))
            return cursor.fetchall()


class LocalRAGEngine:
    """Motor de búsqueda RAG local por TF-IDF y puntuación de palabras clave."""
    def __init__(self, db: SQLiteKnowledgeBase):
        self.db = db

    def search(self, query: str, top_k: int = 3):
        rows = self.db.fetch_all(limit=300)
        if not rows:
            return []

        tokens = re.findall(r"\b\w{3,}\b", query.lower())
        if not tokens:
            return []

        scored_results = []
        for cat, topic, content, keywords in rows:
            text_block = f"{cat} {topic} {content} {keywords or ''}".lower()
            score = 0
            for t in tokens:
                if t in topic.lower():
                    score += 5
                if keywords and t in keywords.lower():
                    score += 4
                if t in cat.lower():
                    score += 3
                if t in content.lower():
                    score += 1
            if score > 0:
                scored_results.append((score, topic, content, cat))

        scored_results.sort(key=lambda x: x[0], reverse=True)
        return [{"topic": topic, "content": content, "category": cat, "score": score} for score, topic, content, cat in scored_results[:top_k]]


class LiveWebKnowledgeFetcher:
    """Conector para buscar en internet en tiempo real y guardar información fresca en la BD local."""
    
    @staticmethod
    def search_wikipedia(query: str, db: SQLiteKnowledgeBase = None):
        try:
            url = f"https://es.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(query)}"
            r = requests.get(url, headers={"User-Agent": "FlowAI/2.0"}, timeout=3)
            if r.status_code == 200:
                data = r.json()
                extract = data.get("extract", "")
                title = data.get("title", query)
                if extract and len(extract) > 40:
                    if db:
                        db.add_knowledge(
                            category="web_wikipedia",
                            topic=f"Wikipedia: {title}",
                            content=extract,
                            keywords=f"{query} wikipedia resumen",
                            source="Wikipedia ES (En vivo)"
                        )
                    return f"**Wikipedia ({title}):** {extract}"
        except Exception as e:
            print(f"Error consultando Wikipedia: {e}")
        return None

    @staticmethod
    def search_duckduckgo(query: str, db: SQLiteKnowledgeBase = None):
        try:
            url = f"https://api.duckduckgo.com/?q={urllib.parse.quote(query)}&format=json&no_redirect=1&no_html=1&kl=es-es"
            r = requests.get(url, timeout=3)
            if r.status_code == 200:
                data = r.json()
                abstract = data.get("AbstractText", "")
                heading = data.get("Heading", query)
                if abstract:
                    if db:
                        db.add_knowledge(
                            category="web_duckduckgo",
                            topic=f"Info Web: {heading}",
                            content=abstract,
                            keywords=f"{query} duckduckgo web",
                            source="DuckDuckGo (En vivo)"
                        )
                    return f"**Información de la Red ({heading}):** {abstract}"
        except Exception as e:
            print(f"Error consultando DuckDuckGo: {e}")
        return None

    @classmethod
    def fetch_live_info(cls, query: str, db: SQLiteKnowledgeBase = None):
        wiki_res = cls.search_wikipedia(query, db)
        if wiki_res:
            return wiki_res
        ddg_res = cls.search_duckduckgo(query, db)
        if ddg_res:
            return ddg_res
        return None


class BackgroundKnowledgeUpdater:
    def __init__(self, db: SQLiteKnowledgeBase):
        self.db = db
        self.running = False

    def start_periodic_update(self, interval_seconds=21600):
        def _run():
            self.running = True
            while self.running:
                try:
                    self._update_knowledge()
                except Exception as e:
                    print(f"Error en auto-actualizador de conocimientos: {e}")
                for _ in range(interval_seconds):
                    if not self.running: break
                    threading.Event().wait(1)

        t = threading.Thread(target=_run, daemon=True).start()

    def _update_knowledge(self):
        print("[*] Flow Knowledge Updater: Consultando actualizaciones online...")
        temas_a_explorar = [
            "Psicología positiva", "Bienestar emocional", "Resiliencia",
            "Estoicismo", "Inteligencia emocional", "Mindfulness", "Neurobiología del sueño"
        ]
        for tema in temas_a_explorar:
            LiveWebKnowledgeFetcher.fetch_live_info(tema, self.db)


knowledge_db = SQLiteKnowledgeBase()
rag_engine = LocalRAGEngine(knowledge_db)
updater = BackgroundKnowledgeUpdater(knowledge_db)
updater.start_periodic_update()
