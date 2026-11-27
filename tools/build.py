#!/usr/bin/env python3
"""Builds the portada of isuniverse.dev (repository ismael-sarmiento.github.io), the same way IsAcademy and IsProfile work:

  index.html             the page, in Spanish with data-i18n keys (English is /?lang=en, no /en/ folder)
  i18n/es.json, en.json  { "key": "text" } dictionaries for the shared i18n module (/assets/ds/i18n.js)
  404.html · redirects of the old CV addresses (/index_en.html, /articles/…) to IsProfile in /profile/
  robots.txt · sitemap.xml (index of the portada, /profile/, /academy/ and /game/ sitemaps) · sitemap-portada.xml

    python3 tools/build.py 20261014a      # the argument is the asset version (cache busting)
"""
import base64
import hashlib
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = sys.argv[1] if len(sys.argv) > 1 else '20261014a'
SITE = 'https://isuniverse.dev'
TODAY = '2026-11-10'
CF_TOKEN = '1af8978bb58b4f6cb3771790a71c784c'  # Cloudflare Web Analytics
EMAIL = 'ismaelantonio.professional@gmail.com'
LINKEDIN = 'https://www.linkedin.com/in/ismael-sarmiento/'
GITHUB = 'https://github.com/ismael-sarmiento'
e = lambda s: html.escape(str(s), quote=True)

# every text of the portada; the keys are the data-i18n keys of the page
TEXT = {
    'meta.title': ('Ismael Sarmiento · Datos, IA y educación', 'Ismael Sarmiento · Data, AI and education'),
    'meta.description': ('Ismael Sarmiento diseña y construye plataformas de datos e IA gobernadas y confiables, y fundó IsAcademy para enseñar a pensar con datos e IA. IsProfile, academia y código abierto.',
                         'Ismael Sarmiento designs and builds governed, reliable data and AI platforms, and founded IsAcademy to teach people to think with data and AI. IsProfile, academy and open source.'),
    'skip': ('Ir al contenido', 'Skip to content'),
    'langLabel': ('Cambiar a inglés', 'Switch to Spanish'),
    'langShort': ('EN', 'ES'),
    'language.error': ('No hemos podido cargar el idioma. Vuelve a intentarlo con el botón de idioma.', 'We could not load the language. Please try the language button again.'),
    'theme': ('Cambiar modo claro / oscuro', 'Toggle light / dark mode'),
    'homeHref': ('/', '/?lang=en'),
    'eyebrow': ('Datos · IA · Educación', 'Data · AI · Education'),
    'lead': ('Diseño y construyo plataformas de datos e IA gobernadas y confiables que ayudan a las organizaciones a decidir mejor y a crecer con impacto real.',
             'I design and build governed, reliable data and AI platforms that help organisations make better decisions and grow with real impact.'),
    'about.title': ('Sobre mí', 'About me'),
    'about.0': ('Llevo casi una década construyendo plataformas de datos: empecé en Autana con analítica social y geográfica, pasé por la banca (BBVA Next Technologies, Santander Global Tech) y por StratioBD, y hoy lidero Data Management en salud digital en Savana.',
                'For almost a decade I have been building data platforms: I started at Autana with social and geographic analytics, moved through banking (BBVA Next Technologies, Santander Global Tech) and StratioBD, and today I lead Data Management in digital health at Savana.'),
    'about.1': ('Me obsesiona que el dato sea algo en lo que se pueda confiar: gobernado, interoperable (HL7 FHIR, OMOP CDM) y con una calidad que se mide (UNE 0081). Tengo la certificación CDMP de DAMA International.',
                'I am obsessed with data people can trust: governed, interoperable (HL7 FHIR, OMOP CDM) and with measurable quality (UNE 0081). I hold the CDMP certification from DAMA International.'),
    'about.2': ('Y como aprender sigue siendo algo humano, fundé <a href="/academy/">IsAcademy</a> para enseñar a pensar con datos e IA.',
                'And because learning is still human, I founded <a href="/academy/?lang=en">IsAcademy</a> to teach people to think with data and AI.'),
    'intro.title': ('Ismael Sarmiento · Inicio', 'Ismael Sarmiento · Home'),
    'intro.skip': ('Saltar intro', 'Skip intro'),
    'intro.enter': ('Conocerme', 'Get to know me'),
    'projects': ('Proyectos', 'Projects'),
    'door.0.text': ('Mi trayectoria en Savana, StratioBD, Santander Global Tech y BBVA Next Technologies: gobierno, interoperabilidad y calidad del dato.',
                    'My career at Savana, StratioBD, Santander Global Tech and BBVA Next Technologies: data governance, interoperability and quality.'),
    'door.0.cta': ('Ver IsProfile', 'View IsProfile'),
    'door.0.href': ('/profile/', '/profile/?lang=en'),
    'door.1.text': ('Mi academia online de programación, datos e IA, con clases personalizadas para todas las edades.',
                    'My online academy for programming, data and AI, with tailored lessons for all ages.'),
    'door.1.cta': ('Conocer IsAcademy', 'Discover IsAcademy'),
    'door.1.href': ('/academy/', '/academy/?lang=en'),
    'door.2.text': ('El juego de mundo abierto de IsAcademy: recorre Neo Academia y aprende datos e IA jugando, en el navegador.',
                    "IsAcademy's open-world game: explore Neo Academia and learn data and AI by playing, in your browser."),
    'door.2.cta': ('Jugar a IsGame', 'Play IsGame'),
    'door.2.href': ('/game/', '/game/?lang=en'),
    'door.3.text': ('Mi código abierto: kimera-\u2060python, utilidades de Python para ETL, SQLAlchemy y AWS S3 (2020–\u20602022).',
                    'My open source: kimera-\u2060python, Python utilities for ETL, SQLAlchemy and AWS S3 (2020–\u20602022).'),
    'door.3.cta': ('Ver en GitHub', 'View on GitHub'),
    'contact': ('Contacto', 'Contact'),
    'mail': ('Correo', 'Email'),
    'privacy.label': ('Privacidad', 'Privacy'),
    'privacy.href': ('/privacy/', '/privacy/?lang=en'),
    'top': ('Volver arriba', 'Back to top'),
    'nf.title': ('Esta página no existe', 'This page does not exist'),
    'nf.lead': ('Puede que el enlace esté mal escrito o que la página se haya movido.', 'The link may be mistyped or the page may have moved.'),
    'nf.home': ('Ir al inicio', 'Go to home'),
    'waHref': ('https://wa.me/34613371874?text=Hola%20Ismael%2C%20he%20visto%20tu%20web%20y%20me%20gustar%C3%ADa%20hablar%20contigo.', 'https://wa.me/34613371874?text=Hi%20Ismael%2C%20I%20saw%20your%20website%20and%20would%20like%20to%20talk%20with%20you.'),
}
TEXT['privacy.title'] = ('Privacidad y datos', 'Privacy and data')
TEXT['privacy.date'] = ('Actualizado: 10 de noviembre de 2026', 'Updated: 10 November 2026')
TEXT['privacy.0.title'] = ('Responsable y contacto', 'Controller and contact')
TEXT['privacy.0.body'] = ('Ismael Sarmiento es responsable de estas webs (Inicio, IsProfile, IsAcademy e IsGame) y de IsPanel, su panel privado. Para consultas y derechos: <a href="mailto:ismaelantonio.professional@gmail.com">ismaelantonio.professional@gmail.com</a>.', 'Ismael Sarmiento is the controller for these websites (Home, IsProfile, IsAcademy and IsGame) and IsPanel, his private dashboard. For questions and rights: <a href="mailto:ismaelantonio.professional@gmail.com">ismaelantonio.professional@gmail.com</a>.')
TEXT['privacy.1.title'] = ('Solicitudes de contacto · 90 días', 'Contact requests · 90 days')
TEXT['privacy.1.body'] = ('Al enviar un formulario se tratan los datos facilitados (nombre, email, mensaje y, cuando los aportes, teléfono, empresa, interés y nivel), web e idioma de origen. Se guardan en una bandeja privada durante 90 días para responder y hacer seguimiento, junto con la IP y el contexto de conexión que Cloudflare facilite. La casilla del formulario recoge tu aceptación; no se usa para suscribirte a publicidad. Puedes retirar tu consentimiento y solicitar la supresión por correo.', 'Submitting a form processes the details you provide (name, email, message and, if supplied, phone, company, interest and level), source website and language. They are kept in a private inbox for 90 days to reply and follow up, with the IP address and available Cloudflare connection context. The form checkbox records your agreement; it does not subscribe you to advertising. You may withdraw consent and request deletion by email.')
TEXT['privacy.2.title'] = ('Visitas detalladas · 30 días', 'Detailed visits · 30 days')
TEXT['privacy.2.body'] = ('Una señal por carga de página permite revisar uso y funcionamiento: ruta sin parámetros, dominio de procedencia e idioma. Cloudflare puede aportar IP, país, región, ciudad, ubicación aproximada, zona horaria, operador/ASN, centro de datos, protocolo, TLS y tiempos de conexión; se derivan familias de navegador, sistema y dispositivo. Solo se conserva lo disponible y validado, durante 30 días. La ubicación no verifica una identidad o domicilio. No se guardan cookies de seguimiento, identificadores persistentes ni el User-Agent completo. Se respetan Do Not Track y Global Privacy Control para esta señal. Puedes activar esas preferencias o solicitar oposición/supresión por correo.', 'One signal per page load helps review usage and operation: path without query parameters, referring domain and language. Cloudflare may supply IP address, country, region, city, approximate location, time zone, network/ASN, data centre, protocol, TLS and connection timing; browser, operating system and device families are derived. Only available, validated fields are retained, for 30 days. Location does not verify identity or a home address. No tracking cookies, persistent identifiers or full User-Agent are stored. This signal respects Do Not Track and Global Privacy Control. You can enable those preferences or request objection/deletion by email.')
TEXT['privacy.6.title'] = ('IsGame · tu partida, solo en tu navegador', 'IsGame · your game, only in your browser')
TEXT['privacy.6.body'] = ('IsGame guarda tu progreso y tus ajustes solo en tu navegador (almacenamiento local); no los envía a ningún servidor. Como las demás webs, solo envía la señal de página descrita en «Visitas detalladas». Puedes borrarlos desde el propio juego (Pausa › Partida › Borrar progreso) o limpiando los datos del sitio en tu navegador.', 'IsGame keeps your progress and settings only in your browser (local storage); it does not send them to any server. Like the other websites, it only sends the page signal described in «Detailed visits». You can delete them in the game itself (Pause › Game › Reset progress) or by clearing the site data in your browser.')
TEXT['privacy.3.title'] = ('Proveedores y acceso privado', 'Providers and private access')
TEXT['privacy.3.body'] = ('GitHub Pages sirve las webs. Cloudflare proporciona protección Turnstile, Workers, métricas agregadas Web Analytics/Analytics Engine y almacenamiento D1/KV; la base privada D1 se configura con jurisdicción UE. Resend procesa las notificaciones y los informes enviados al propietario; Gmail recibe su correo. Estos proveedores tratan los datos necesarios según sus propias condiciones, con posible tratamiento internacional. El panel requiere un enlace de un uso (15 minutos); la cookie de sesión privada dura hasta 30 días. Los informes resumen actividad; no incluyen IP, mensajes ni fichas completas.', 'GitHub Pages serves the websites. Cloudflare provides Turnstile protection, Workers, aggregate Web Analytics/Analytics Engine metrics and D1/KV storage; the private D1 database is configured with EU jurisdiction. Resend processes notifications and reports sent to the owner; Gmail receives his email. These providers process necessary data under their own terms, with possible international processing. The panel requires a single-use link (15 minutes); its private session cookie lasts up to 30 days. Reports summarise activity without IP addresses, messages or full contact records.')
TEXT['privacy.4.title'] = ('Caducidad y copias', 'Expiry and copies')
TEXT['privacy.4.body'] = ('Los registros caducados dejan de estar disponibles en el panel y una limpieza diaria elimina las filas. Las copias de recuperación de Cloudflare pueden conservarlas durante una ventana adicional (7 días en Free o 30 en Paid). Los correos de solicitudes e informes, logs de proveedores y métricas agregadas tienen un ciclo separado; los plazos del panel no los borran automáticamente. Los metadatos de informes se conservan 30 días y las huellas de enlaces de acceso hasta su caducidad. No se vende esta información.', 'Expired records become unavailable in the panel and daily cleanup removes the rows. Cloudflare recovery copies may retain them for an additional window (7 days on Free or 30 on Paid). Request emails, reports, provider logs and aggregate metrics have a separate lifecycle; panel retention does not automatically delete them. Report metadata is kept for 30 days and login-link fingerprints until expiry. This information is not sold.')
TEXT['privacy.5.title'] = ('Tus derechos y más información', 'Your rights and more information')
TEXT['privacy.5.body'] = ('Puedes solicitar acceso, rectificación, supresión, limitación, oposición y portabilidad cuando corresponda, y retirar tu consentimiento, escribiendo al correo anterior. Si consideras que tus derechos no se atienden, puedes acudir a la <a href="https://www.aepd.es/" rel="noopener noreferrer">AEPD</a>. Consulta también <a href="https://www.cloudflare.com/privacypolicy/" rel="noopener noreferrer">Cloudflare</a>, <a href="https://www.cloudflare.com/turnstile-privacy-policy/" rel="noopener noreferrer">Turnstile</a>, <a href="https://resend.com/legal/privacy-policy" rel="noopener noreferrer">Resend</a> y <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener noreferrer">GitHub</a>.', 'You can request access, correction, deletion, restriction, objection and portability where applicable, and withdraw consent, by emailing the address above. If you believe your rights have not been respected, you may contact the <a href="https://www.aepd.es/" rel="noopener noreferrer">AEPD</a>. See also <a href="https://www.cloudflare.com/privacypolicy/" rel="noopener noreferrer">Cloudflare</a>, <a href="https://www.cloudflare.com/turnstile-privacy-policy/" rel="noopener noreferrer">Turnstile</a>, <a href="https://resend.com/legal/privacy-policy" rel="noopener noreferrer">Resend</a> and <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener noreferrer">GitHub</a>.')
TEXT['photo.linkedin'] = ('Ver el perfil de Ismael Sarmiento en LinkedIn (se abre en una pestaña nueva)', 'View Ismael Sarmiento’s LinkedIn profile (opens in a new tab)')
ES = {k: v[0] for k, v in TEXT.items()}
EN = {k: v[1] for k, v in TEXT.items()}
# each door carries the mark of its site: the IsProfile, IsAcademy and IsGame logos and Kimera Tools' «K_»
# the mark IS the title of the card (F10): the name is never written twice; screen readers read «IsProfile»…
DOORS = [('IsProfile', 'door.0.href', None, '<span class="door-mark mark-isa"><b>Is</b>Profile</span>'),
         ('IsAcademy', 'door.1.href', None, '<span class="door-mark mark-isa"><b>Is</b>Academy</span>'),
         ('IsGame', 'door.2.href', None, '<span class="door-mark mark-isa"><b>Is</b>Game</span>'),
         ('Kimera Tools', None, 'https://github.com/kimera-tools', '<span class="door-mark mark-isa mark-k"><b>K</b>imera Tools<i aria-hidden="true">_</i></span>')]

# Alan on Inicio: the same assistant as IsProfile and IsAcademy (/assets/ds/assistant.js), fed with the public story of
# this page. Answers shared with the CV FAQ keep its wording (cv/data/content.json); nothing here is new information.
MAIL, CV_PDF = f'mailto:{EMAIL}', {'es': '/profile/ismael-sarmiento-cv.pdf', 'en': '/profile/ismael-sarmiento-cv-en.pdf'}
ALAN = {
    'es': {
        'assistant': {
            'name': 'Alan', 'badge': 'Beta', 'subtitle': 'Asistente local de la web · sin datos privados ni modelos externos',
            'open': '¿Te ayudo?', 'openLabel': 'Abrir el asistente', 'close': 'Cerrar el asistente', 'typing': 'Alan está escribiendo…',
            'placeholder': 'Escribe tu pregunta…', 'send': 'Enviar',
            'greeting': '¡Hola! Soy Alan, el asistente local de la web de Ismael (versión beta). Respondo solo con el contenido público de esta web: no uso datos privados ni modelos externos.',
            'suggestions': ['¿Quién es Ismael?', '¿Qué es IsAcademy?', '¿Qué es Kimera Tools?', '¿Cómo contacto con él?'],
            'fallback': {'answer': 'No tengo una respuesta exacta para eso en esta versión beta. Puedo contarte quién es Ismael, su trayectoria, IsAcademy, IsGame, Kimera Tools, su CV o cómo contactar con él.',
                         'actions': [{'label': 'Ver IsProfile', 'href': '/profile/'}]},
        },
        'faq': [
            {'q': '¿Quién es Ismael?', 'keywords': ['quien', 'ismael', 'sarmiento', 'presentacion', 'sobre'],
             'a': 'Ismael Sarmiento diseña y construye plataformas de datos e IA, y es el fundador de IsAcademy. Lleva casi una década construyendo plataformas de datos: empezó en Autana con analítica social y geográfica, pasó por la banca (BBVA Next Technologies, Santander Global Tech) y por StratioBD, y hoy lidera Data Management en salud digital en Savana. Tiene la certificación CDMP de DAMA International.',
             'actions': [{'label': 'Ver IsProfile', 'href': '/profile/'}]},
            {'q': '¿Cuál es su foco principal?', 'keywords': ['foco', 'principal', 'perfil', 'especializacion'],
             'a': 'Su foco es diseñar y construir plataformas de datos e IA gobernadas y confiables que ayudan a las organizaciones a decidir mejor y a crecer con impacto real, combinando ejecución técnica, criterio arquitectónico y liderazgo de equipos.'},
            {'q': '¿Qué hace en Savana?', 'keywords': ['savana', 'head', 'lead', 'data management'],
             'a': 'En Savana pasó de Senior Data Engineer a Lead Data Engineer y después a Head of Data Management, impulsando interoperabilidad clínica con FHIR y OMOP, plataformas de calidad del dato, catálogo y metadatos con herramientas open source de gobierno del dato, y control del ciclo de vida del dato.'},
            {'q': '¿Cuál es su trayectoria?', 'keywords': ['autana', 'bbva', 'career', 'companies', 'empresas', 'experience', 'experiencia', 'santander', 'stratio', 'stratiobd', 'trayectoria'],
             'a': 'Su trayectoria pasa por Autana Consultores de Tecnología, BBVA Next Technologies, Santander Global Tech, StratioBD y Savana: una evolución desde el desarrollo de software y las plataformas de datos hasta liderar Data Management, con foco en gobierno, interoperabilidad y calidad del dato.',
             'actions': [{'label': 'Ver IsProfile', 'href': '/profile/'}]},
            {'q': '¿Qué certificaciones tiene?', 'keywords': ['certificacion', 'certificaciones', 'cdmp', 'dama', 'fhir', 'snomed', 'mondragon', 'titulo'],
             'a': 'Tiene la certificación CDMP (Associate) de DAMA International (2026) y es miembro activo de DAMA Spain. También es FHIR Foundational Implementer (2025), Experto en Gobierno y Gestión Estratégica de Datos por Mondragon Unibertsitatea (2024) y tiene los fundamentos de terminología SNOMED CT (2026).'},
            {'q': '¿Lidera equipos?', 'keywords': ['lidera', 'liderazgo', 'lider', 'equipo', 'equipos', 'head', 'manager', 'gestion', 'responsable'],
             'a': 'Sí. Como Head of Data Management en Savana lidera el área de Data Management y equipos de datos de alto rendimiento, sin perder cercanía con la arquitectura, la construcción de soluciones y el diseño de producto.'},
            {'q': '¿Qué es IsAcademy?', 'keywords': ['isacademy', 'academia', 'alumnos', 'cursos', 'fundador', 'clases'],
             'a': 'IsAcademy es la academia online de programación, datos e IA que Ismael fundó en 2023: clases personalizadas de Python, SQL, Big Data, Data Engineering e IA para todas las edades. Su lema: la IA te da respuestas; aquí te enseñamos a pensar.',
             'actions': [{'label': 'Conocer IsAcademy', 'href': '/academy/'}]},
            {'q': '¿Qué es IsGame?', 'keywords': ['isgame', 'juego', 'jugar', 'neo academia', 'mundo abierto', 'game'],
             'a': 'IsGame es el juego de mundo abierto de IsAcademy: recorres Neo Academia, una ciudad de datos e IA, hablas con seis mentores y aprendes jugando, directamente en el navegador. Tu progreso se guarda solo en tu navegador.',
             'actions': [{'label': 'Jugar a IsGame', 'href': '/game/'}, {'label': 'Conocer IsAcademy', 'href': '/academy/'}]},
            {'q': '¿Qué es Kimera Tools?', 'keywords': ['kimera', 'tools', 'codigo', 'abierto', 'github', 'python', 'open source'],
             'a': 'Kimera Tools es su código abierto: kimera-python, utilidades de Python para ETL, SQLAlchemy y AWS S3 (2020–\u20602022).',
             'actions': [{'label': 'Ver en GitHub', 'href': 'https://github.com/kimera-tools'}]},
            {'q': '¿Dónde veo su CV?', 'keywords': ['cv', 'curriculum', 'pdf', 'descargar', 'resume'],
             'a': 'IsProfile cuenta su trayectoria en Savana, StratioBD, Santander Global Tech y BBVA Next Technologies, en español e inglés, y también se descarga en PDF.',
             'actions': [{'label': 'Ver IsProfile', 'href': '/profile/'}, {'label': 'Descargar PDF', 'href': CV_PDF['es']}]},
            {'q': '¿Cómo contacto con él?', 'keywords': ['contacto', 'contactar', 'correo', 'email', 'escribir', 'linkedin', 'hablar', 'whatsapp', 'telefono', 'llamar', 'movil'],
             'a': f'Por correo ({EMAIL}), por WhatsApp o teléfono (+34 613 371 874) o por LinkedIn. Todo está al pie de esta página.',
             'actions': [{'label': 'WhatsApp', 'href': 'https://wa.me/34613371874?text=Hola%20Ismael%2C%20he%20visto%20tu%20web%20y%20me%20gustar%C3%ADa%20hablar%20contigo.'}, {'label': 'Escribir un correo', 'href': MAIL}, {'label': 'LinkedIn', 'href': LINKEDIN}]},
            {'q': '¿Qué puedes hacer?', 'keywords': ['puedes hacer', 'capacidades', 'asistente', 'ayuda'],
             'a': 'Puedo contarte quién es Ismael, resumir su trayectoria, explicarte IsAcademy, IsGame y Kimera Tools, y llevarte a IsProfile o a su contacto.'},
            {'q': '¿Puedes dar datos privados?', 'keywords': ['privados', 'confidencial', 'datos', 'secretos', 'privacidad'],
             'a': 'No. Este asistente está limitado al contenido público de esta web y no tiene acceso a datos privados, credenciales, métricas sensibles ni información confidencial de Ismael o de las empresas en las que ha trabajado.'},
        ],
    },
    'en': {
        'assistant': {
            'name': 'Alan', 'badge': 'Beta', 'subtitle': 'Local site assistant · no private data, no external models',
            'open': 'Can I help?', 'openLabel': 'Open the assistant', 'close': 'Close the assistant', 'typing': 'Alan is typing…',
            'placeholder': 'Type your question…', 'send': 'Send',
            'greeting': "Hi! I'm Alan, the local assistant of Ismael's site (beta). I only answer from the public content of this site: no private data and no external models.",
            'suggestions': ['Who is Ismael?', 'What is IsAcademy?', 'What is Kimera Tools?', 'How can I contact him?'],
            'fallback': {'answer': 'I do not have an exact answer for that in this beta version. I can tell you who Ismael is, his career, IsAcademy, IsGame, Kimera Tools, his CV or how to contact him.',
                         'actions': [{'label': 'View IsProfile', 'href': '/profile/?lang=en'}]},
        },
        'faq': [
            {'q': 'Who is Ismael?', 'keywords': ['who', 'ismael', 'sarmiento', 'introduction', 'about'],
             'a': 'Ismael Sarmiento designs and builds data and AI platforms, and is the founder of IsAcademy. For almost a decade he has been building data platforms: he started at Autana with social and geographic analytics, moved through banking (BBVA Next Technologies, Santander Global Tech) and StratioBD, and today he leads Data Management in digital health at Savana. He holds the CDMP certification from DAMA International.',
             'actions': [{'label': 'View IsProfile', 'href': '/profile/?lang=en'}]},
            {'q': 'What is his main focus?', 'keywords': ['focus', 'main', 'specialization', 'profile'],
             'a': 'His focus is designing and building governed, reliable data and AI platforms that help organisations make better decisions and grow with real impact, combining technical execution, architectural judgment and team leadership.'},
            {'q': 'What does he do at Savana?', 'keywords': ['savana', 'head', 'lead', 'data management'],
             'a': 'At Savana, he progressed from Senior Data Engineer to Lead Data Engineer and then to Head of Data Management, driving clinical interoperability with FHIR and OMOP, data quality platforms, metadata and cataloguing with open-source data governance tools, and lifecycle control.'},
            {'q': 'What is his career path?', 'keywords': ['autana', 'bbva', 'career', 'companies', 'empresas', 'experience', 'experiencia', 'path', 'santander', 'stratio', 'stratiobd'],
             'a': 'His path goes through Autana Consultores de Tecnología, BBVA Next Technologies, Santander Global Tech, StratioBD and Savana: an evolution from software development and data platforms to leading Data Management, focused on data governance, interoperability and quality.',
             'actions': [{'label': 'View IsProfile', 'href': '/profile/?lang=en'}]},
            {'q': 'What certifications does he hold?', 'keywords': ['certification', 'certifications', 'cdmp', 'dama', 'fhir', 'snomed', 'mondragon', 'degree'],
             'a': 'He holds the CDMP (Associate) certification from DAMA International (2026) and is an active member of DAMA Spain. He is also a FHIR Foundational Implementer (2025), an Expert in Data Governance and Strategic Data Management from Mondragon Unibertsitatea (2024) and holds SNOMED CT terminology fundamentals (2026).'},
            {'q': 'Does he lead teams?', 'keywords': ['lead', 'leads', 'leadership', 'leader', 'team', 'teams', 'head', 'manager', 'management'],
             'a': 'Yes. As Head of Data Management at Savana he leads the Data Management area and high-performing data teams, while staying close to architecture, solution building and product design.'},
            {'q': 'What is IsAcademy?', 'keywords': ['isacademy', 'academy', 'students', 'courses', 'founder', 'lessons'],
             'a': 'IsAcademy is the online academy for programming, data and AI that Ismael founded in 2023: tailored lessons in Python, SQL, Big Data, Data Engineering and AI for all ages. Its motto: AI gives you answers; here we teach you how to think.',
             'actions': [{'label': 'Discover IsAcademy', 'href': '/academy/?lang=en'}]},
            {'q': 'What is IsGame?', 'keywords': ['isgame', 'game', 'play', 'neo academia', 'open world', 'open-world'],
             'a': "IsGame is IsAcademy's open-world game: you explore Neo Academia, a city of data and AI, talk to six mentors and learn by playing, right in your browser. Your progress stays in your browser.",
             'actions': [{'label': 'Play IsGame', 'href': '/game/?lang=en'}, {'label': 'Discover IsAcademy', 'href': '/academy/?lang=en'}]},
            {'q': 'What is Kimera Tools?', 'keywords': ['kimera', 'tools', 'code', 'open source', 'github', 'python'],
             'a': 'Kimera Tools is his open source: kimera-python, Python utilities for ETL, SQLAlchemy and AWS S3 (2020–\u20602022).',
             'actions': [{'label': 'View on GitHub', 'href': 'https://github.com/kimera-tools'}]},
            {'q': 'Where can I see his CV?', 'keywords': ['cv', 'resume', 'curriculum', 'pdf', 'download'],
             'a': 'IsProfile tells his career at Savana, StratioBD, Santander Global Tech and BBVA Next Technologies, in Spanish and English, and it can also be downloaded as a PDF.',
             'actions': [{'label': 'View IsProfile', 'href': '/profile/?lang=en'}, {'label': 'Download PDF', 'href': CV_PDF['en']}]},
            {'q': 'How can I contact him?', 'keywords': ['contact', 'email', 'mail', 'write', 'linkedin', 'reach', 'talk', 'whatsapp', 'phone', 'call', 'mobile'],
             'a': f'By email ({EMAIL}), on WhatsApp or by phone (+34 613 371 874), or on LinkedIn. Everything is at the foot of this page.',
             'actions': [{'label': 'WhatsApp', 'href': 'https://wa.me/34613371874?text=Hi%20Ismael%2C%20I%20saw%20your%20website%20and%20would%20like%20to%20talk%20with%20you.'}, {'label': 'Send an email', 'href': MAIL}, {'label': 'LinkedIn', 'href': LINKEDIN}]},
            {'q': 'What can you do?', 'keywords': ['can you do', 'capabilities', 'assistant', 'help'],
             'a': 'I can tell you who Ismael is, summarise his career, explain IsAcademy, IsGame and Kimera Tools, and take you to IsProfile or his contact details.'},
            {'q': 'Can you share private data?', 'keywords': ['private data', 'confidential', 'credentials', 'sensitive', 'privacy'],
             'a': 'No. This assistant is limited to the public content of this site and has no access to private data, credentials, sensitive metrics, or confidential information from Ismael or the companies he has worked with.'},
        ],
    },
}

# before the first paint: .js, the stored theme, .i18n-wait while a stored English choice loads (no Spanish flash) and
# .sig-handoff when the visitor arrives from another intro with the signature already written (intro.js)
BOOT = ("var d=document.documentElement;try{var t=localStorage.getItem('isa-theme');"
        "if(t==='light'||t==='dark')d.dataset.theme=t;var q=new URLSearchParams(location.search).get('lang');"
        "if(q==='en'||(q!=='es'&&localStorage.getItem('isa-lang')==='en'))d.classList.add('i18n-wait');"
        "var h=+sessionStorage.getItem('sig-handoff');if(h&&Date.now()-h<4000)d.classList.add('sig-handoff')}catch(e){}")
BOOT += '\n' + (ROOT / 'assets/ds/startup.js').read_text()
MODULES = ['/assets/ds/ds.js', '/assets/ds/frame-guard.js', '/assets/ds/views.js', '/assets/ds/favicon.js', '/assets/ds/i18n.js', '/assets/ds/signature.js', '/assets/ds/fx.js', '/assets/ds/intro.js',
           '/assets/ds/avatar.js', '/assets/ds/assistant.js', '/assets/hub.js']
IMPORT_MAP = json.dumps({'imports': {m: f'{m}?v={VERSION}' for m in MODULES}}, separators=(',', ':'))
# Prefetch (HTML only, no script runs, so no visit is counted) of a same-origin page when the visitor is about to open
# it (hover or touch start: «moderate»). Not PDFs, downloads, nofollow or new-tab links. Chrome and Edge; elsewhere
# nothing happens. Modern Web Guidance: improve-next-page-load-performance. Same rule in every site of the universe.
SPECULATION = json.dumps({'prefetch': [{'where': {'and': [{'href_matches': '/*'}, {'not': {'href_matches': '/*.pdf'}},
                         {'not': {'selector_matches': '[download], [rel~="nofollow"], [target="_blank"]'}}]}, 'eagerness': 'moderate'}]},
                         separators=(',', ':'))
sha = lambda s: base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()
CSP = ("default-src 'self'; script-src 'self' https://static.cloudflareinsights.com "
       f"'sha256-{sha(BOOT)}' 'sha256-{sha(IMPORT_MAP)}' 'sha256-{sha(SPECULATION)}'; style-src 'self'; img-src 'self' data:; font-src 'self'; "
       "connect-src 'self' https://cloudflareinsights.com https://isa-forms.ismaelantonio-professional.workers.dev; object-src 'none'; base-uri 'none'; form-action 'none'")
WORD, WX = 'mael Sarmiento', 296
SIG = f'''<svg class="sig" viewBox="0 0 {WX + len(WORD) * 78} 330" data-word="{WORD}" aria-hidden="true" focusable="false">
          <defs>
            <linearGradient id="hs-edge" x1="0" x2="1"><stop offset="0" stop-color="#fff"/><stop offset=".9" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
            <mask id="hs-ink" maskUnits="userSpaceOnUse" x="0" y="0" width="3000" height="330"><rect class="ink" x="0" y="0" width="3000" height="330" fill="url(#hs-edge)"/></mask>
          </defs>
          <text class="is is-stroke" x="70" y="250">Is</text>
          <text class="is is-fill" x="70" y="250" mask="url(#hs-ink)">Is</text>
          <text class="word" x="{WX}" y="245">{WORD}</text>
          <rect class="cursor" x="0" y="150" width="6" height="122" rx="3" opacity="0"/>
        </svg>'''
MOON = '<svg class="i-moon" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M20.7 14.4A8.5 8.5 0 0 1 9.6 3.3a.7.7 0 0 0-.8-.8A10.2 10.2 0 1 0 21.5 15a.7.7 0 0 0-.8-.6Z"/></svg>'
SUN = '<svg class="i-sun" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="12" cy="12" r="4" fill="currentColor"/><path stroke="currentColor" stroke-width="2" stroke-linecap="round" d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"/></svg>'

PERSON = {
    '@context': 'https://schema.org',
    '@graph': [
        {'@type': 'WebSite', '@id': f'{SITE}/#website', 'url': f'{SITE}/', 'name': 'Ismael Sarmiento', 'inLanguage': ['es', 'en'],
         'publisher': {'@id': f'{SITE}/#person'}},
        {'@type': 'Person', '@id': f'{SITE}/#person', 'name': 'Ismael Sarmiento', 'alternateName': 'Ismael A. Sarmiento', 'url': f'{SITE}/',
         'image': f'{SITE}/assets/brand/ismael.jpg', 'jobTitle': 'Head of Data Management',
         'worksFor': {'@type': 'Organization', 'name': 'Savana', 'url': 'https://savanamed.com/about-us/'},
         'founder': {'@id': f'{SITE}/academy/#org'},
         'memberOf': {'@type': 'Organization', 'name': 'DAMA Spain', 'url': 'https://www.damaspain.org/'},
         'hasCredential': {'@type': 'EducationalOccupationalCredential', 'name': 'CDMP Certification – Associate', 'credentialCategory': 'certification',
                           'recognizedBy': {'@type': 'Organization', 'name': 'DAMA International'}},
         'knowsAbout': ['Data Governance', 'Clinical Interoperability', 'Data Quality', 'HL7 FHIR', 'OMOP CDM', 'Metadata Management', 'Data Engineering', 'Python'],
         'telephone': '+34 613 371 874',
         'sameAs': [LINKEDIN, GITHUB, 'https://github.com/kimera-tools']},
    ],
}


def T(key, tag='span', cls='', extra='', rich=False):
    c = f' class="{cls}"' if cls else ''
    attr = 'data-i18n-html' if rich else 'data-i18n'
    return f'<{tag}{c} {attr}="{key}"{extra}>{ES[key] if rich else e(ES[key])}</{tag}>'


def A(attr, key):
    data = {'aria-label': 'data-i18n-aria', 'href': 'data-i18n-href'}[attr]
    return f'{attr}="{e(ES[key])}" {data}="{key}"'


def head(title, description, extra=''):
    return f'''<head>
  <meta charset="utf-8">
  <meta http-equiv="Content-Security-Policy" content="{CSP}">
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <meta name="author" content="Ismael Sarmiento">
  <meta name="color-scheme" content="light dark">
  <meta name="theme-color" content="#fbf7ef" media="(prefers-color-scheme: light)" data-theme-color="light">
  <meta name="theme-color" content="#0b1026" media="(prefers-color-scheme: dark)" data-theme-color="dark">
  {extra}
  <link rel="icon" href="/assets/brand/favicon-light.svg" type="image/svg+xml" media="(prefers-color-scheme: light)" data-theme-icon="light">
  <link rel="icon" href="/assets/brand/favicon-dark.svg" type="image/svg+xml" media="(prefers-color-scheme: dark)" data-theme-icon="dark">
  <link rel="icon" href="/assets/brand/favicon-light-32.png" sizes="32x32" type="image/png" media="(prefers-color-scheme: light)" data-theme-icon="light">
  <link rel="icon" href="/assets/brand/favicon-dark-32.png" sizes="32x32" type="image/png" media="(prefers-color-scheme: dark)" data-theme-icon="dark">
  <link rel="apple-touch-icon" href="/assets/brand/apple-touch-icon.png">
  <script>{BOOT}</script>
  <link rel="preload" href="/assets/ds/fonts/allura-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/ds/fonts/space-grotesk-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/ds/tokens.css?v={VERSION}">
  <link rel="stylesheet" href="/assets/ds/base.css?v={VERSION}">
  <link rel="stylesheet" href="/assets/ds/startup.css?v={VERSION}">
  <link rel="stylesheet" href="/assets/ds/intro.css?v={VERSION}">
  <link rel="stylesheet" href="/assets/ds/assistant.css?v={VERSION}">
  <link rel="stylesheet" href="/assets/ds/portrait.css?v={VERSION}">
  <link rel="stylesheet" href="/assets/ds/circuit.css?v={VERSION}">
  <link rel="stylesheet" href="/assets/hub.css?v={VERSION}">
  <script type="importmap">{IMPORT_MAP}</script>
  <script type="speculationrules">{SPECULATION}</script>
  <script type="module" data-startup-entry src="/assets/hub.js?v={VERSION}"></script>
</head>'''


def toggles():
    return (f'<button class="btn btn-icon lang-btn" type="button" data-action="lang" {A("aria-label", "langLabel")}>{T("langShort")}</button>'
            f'<button class="btn btn-icon theme-btn" type="button" data-action="theme" {A("aria-label", "theme")}>{MOON}{SUN}</button>')


# the circuit lines of the brand (/assets/ds/circuit.css): in the intro the same traces as IsAcademy's intro, in the hero a
# column on the right; IsProfile's tools/build.py carries the same two drawings
CIRCUIT_INTRO = '''<svg class="ds-circuit ds-circuit--intro" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
      <path pathLength="1" d="M1600 150 H1380 L1340 190 H1180"/><circle cx="1180" cy="190" r="5"/>
      <path pathLength="1" d="M1600 210 H1440 L1400 250 H1290"/><circle cx="1290" cy="250" r="5"/>
      <path pathLength="1" d="M0 720 H200 L240 680 H380"/><circle cx="380" cy="680" r="5"/>
      <path pathLength="1" d="M0 780 H260 L300 740 H460"/><circle cx="460" cy="740" r="5"/>
    </svg>'''
CIRCUIT_HERO = '''<svg class="ds-circuit ds-circuit--hero" viewBox="0 0 600 600" aria-hidden="true" focusable="false">
        <path pathLength="1" d="M600 120H430l-40 40H300"/><circle cx="300" cy="160" r="4"/>
        <path pathLength="1" d="M600 210H470l-30 30H350"/><circle cx="350" cy="240" r="4"/>
        <path pathLength="1" d="M600 330H500l-50-50H380"/><circle cx="380" cy="280" r="4"/>
        <path pathLength="1" d="M600 430H440l-30 30H330"/><circle cx="330" cy="460" r="4"/>
      </svg>'''


def intro():
    """The intro shared with IsProfile and IsAcademy (/assets/ds/intro.js): the signature, the role, the slogan and two ways in."""
    return f'''<div id="intro" class="intro" role="dialog" aria-modal="true" aria-labelledby="intro-title">
    {CIRCUIT_INTRO}
    <div class="intro-top">{toggles()}<button class="btn" type="button" data-action="skip">{T('intro.skip')}</button></div>
    <div class="intro-stage">
      {T('intro.title', 'p', 'sr-only', ' id="intro-title"')}
      <div class="intro-sig">{SIG}</div>
      <div class="intro-after">
        {T('eyebrow', 'p', 'pill intro-tag')}
        {T('lead', 'p', 'intro-hook')}
      </div>
      <div class="intro-actions">
        <button class="btn btn-primary btn-lg btn-arrow" type="button" data-action="enter">{T('intro.enter')}</button>
        <a class="btn btn-lg" {A('href', 'door.0.href')}>{T('door.0.cta')}</a>
      </div>
    </div>
  </div>'''


def topbar():
    return f'''<header class="topbar">
    <div class="container topbar-row">
      <a class="brand" href="/" {A('href', 'homeHref').replace('href="/" ', '')} aria-label="Ismael Sarmiento"><span class="brand-is" aria-hidden="true">Is</span><span class="brand-name" aria-hidden="true">mael Sarmiento</span></a>
      <div class="tools">{toggles()}</div>
    </div>
    {T('language.error', 'p', 'language-status container', ' id="languageStatus" role="status" hidden')}
  </header>'''


def footer():
    return f'''<footer class="footer">
    <div class="container footer-row">
      <span>© <span data-year>2026</span> Ismael Sarmiento</span>
      <!-- the footer of every site of the universe: the other sites, the ways to reach Ismael, Privacy, back to top (CV, IsAcademy) -->
      <nav class="footer-links" {A('aria-label', 'contact')}>
        <a {A('href', 'door.0.href')}>IsProfile</a>
        <a {A('href', 'door.1.href')}>IsAcademy</a>
        <a {A('href', 'door.2.href')}>IsGame</a>
        <a {A('href', 'waHref')} rel="noopener noreferrer">WhatsApp</a>
        <a href="mailto:{EMAIL}">{T('mail')}</a>
        <a href="{LINKEDIN}" rel="noopener noreferrer me">LinkedIn</a>
        <a href="{GITHUB}" rel="noopener noreferrer me">GitHub</a>
        <a {A('href', 'privacy.href')}>{T('privacy.label')}</a>
      </nav>
      <a class="footer-top" href="#top">{T('top')}</a>
    </div>
  </footer>
  <!-- Cloudflare Web Analytics --><script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "{CF_TOKEN}"}}'></script><!-- End Cloudflare Web Analytics -->'''


def home():
    url = f'{SITE}/'
    extra = f'''<link rel="canonical" href="{url}">
  <link rel="alternate" hreflang="es" href="{url}">
  <link rel="alternate" hreflang="en" href="{url}?lang=en">
  <link rel="alternate" hreflang="x-default" href="{url}">
  <link rel="me" href="{GITHUB}">
  <link rel="me" href="{LINKEDIN}">
  <meta property="og:type" content="profile">
  <meta property="og:site_name" content="Ismael Sarmiento">
  <meta property="og:locale" content="es_ES">
  <meta property="og:locale:alternate" content="en_GB">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{e(ES['meta.title'])}">
  <meta property="og:description" content="{e(ES['lead'])}">
  <meta property="og:image" content="{SITE}/assets/brand/og.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Ismael Sarmiento · Datos · IA · Educación · Fundador de IsAcademy">
  <meta name="twitter:card" content="summary_large_image">
  <script type="application/ld+json">{json.dumps(PERSON, ensure_ascii=False)}</script>'''
    doors = ''
    for i, (name, href_key, fixed, mark) in enumerate(DOORS):
        href = f'href="{fixed}" rel="noopener noreferrer"' if fixed else A('href', href_key)
        doors += f'''
          <a class="card door reveal" {href}>
            <h3 class="door-title">{mark}</h3>
            {T(f'door.{i}.text', 'p')}
            {T(f'door.{i}.cta', 'span', 'btn-link btn-arrow')}
          </a>'''
    alan_json = json.dumps(ALAN, ensure_ascii=False).replace('</', '<\\/')   # inert data for assets/hub.js
    return f'''<!doctype html>
<html lang="es">
{head(ES['meta.title'], ES['meta.description'], extra)}
<body>
  <a class="skip-link" href="#main">{T('skip')}</a>
  {intro()}
  {topbar()}

  <main id="main">
    <section class="hero">
      {CIRCUIT_HERO}
      <div class="container hero-inner stagger">
        <div class="hero-text stagger">
          <h1 class="hero-title reveal"><span class="sr-only">Ismael Sarmiento · </span>{T('lead')}</h1>
          {T('about.title', 'h2', 'about-title reveal')}
          {T('about.0', 'p', 'about reveal')}
          {T('about.1', 'p', 'about reveal')}
          {T('about.2', 'p', 'about reveal', rich=True)}
        </div>
        <a class="portrait hero-photo reveal" href="{LINKEDIN}" target="_blank" rel="noopener noreferrer" {A('aria-label', 'photo.linkedin')}><img src="/assets/brand/ismael.jpg" width="264" height="264" alt="Ismael Sarmiento" fetchpriority="high"></a>
      </div>
    </section>

    <section class="doors" aria-labelledby="doors-title">
      <div class="container">
        {T('projects', 'h2', 'sr-only', ' id="doors-title"')}
        <div class="door-grid stagger">{doors}
        </div>
      </div>
    </section>
  </main>

  {footer()}
  <script type="application/json" id="alan-data">{alan_json}</script>
</body>
</html>
'''


def privacy():
    css = '.privacy-page main{max-width:900px;padding-block:7rem 3rem;line-height:1.75}.privacy-page section{margin-block:1rem;padding:clamp(1rem,4vw,2rem)}.privacy-page section h2{font-size:clamp(1.2rem,3vw,1.5rem);line-height:1.3}.privacy-page section p{margin-bottom:0}'
    extra = f'<link rel="canonical" href="{SITE}/privacy/"><style>' + css + '</style>'
    page_head = head('Privacidad · Ismael Sarmiento', 'Datos, conservación, proveedores y derechos de las webs de Ismael Sarmiento.', extra).replace("style-src 'self'", f"style-src 'self' 'sha256-{sha(css)}'")
    sections = ''.join(f'<section class="card card--static">{T(f"privacy.{i}.title", "h2")}{T(f"privacy.{i}.body", "p", rich=True)}</section>' for i in (0, 1, 2, 6, 3, 4, 5))   # 6 = IsGame, after the visits it does not send
    return f'''<!doctype html>
<html lang="es">
{page_head}
<body class="privacy-page">
  <a class="skip-link" href="#main">{T('skip')}</a>
  {topbar()}
  <main id="main" class="container">
    {T('privacy.title', 'h1')}{T('privacy.date', 'p', 'muted')}
    {sections}
  </main>
  {footer()}
</body>
</html>'''


LEGACY_PAGES = {
    'cv/index.html': ('/profile/', 'IsProfile'),
    'cv/index_en.html': ('/profile/?lang=en', 'IsProfile (English)'),
    'isacademy/index.html': ('/academy/', 'IsAcademy'),
    'isgame/index.html': ('/game/', 'IsGame'),
    'stopbullyn/index.html': ('https://demos.isuniverse.dev/stopbullying/', 'Stopbullying'),
    'bussiness/index.html': ('/business/', 'IsBusiness'),
}


def redirect(target, title):
    """Point old landing pages to their current, fixed destinations."""
    canonical = SITE + target if target.startswith('/') else target
    return f'''<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <title>{e(title)}</title>
  <meta name="robots" content="noindex">
  <link rel="canonical" href="{e(canonical)}">
  <meta http-equiv="refresh" content="0; url={e(target)}">
</head>
<body>
  <p><a href="{e(target)}">{e(title)}: {e(canonical)}</a></p>
</body>
</html>
'''


def not_found():
    return f'''<!doctype html>
<html lang="es">
{head('Página no encontrada · Ismael Sarmiento', 'Esta página no existe.', '<meta name="robots" content="noindex">')}
<body>
  {topbar()}
  <main id="main" class="container nf">
    {T('nf.title', 'h1')}
    <p class="nf-code">Error 404</p>
    {T('nf.lead', 'p', 'lead')}
    <p class="nf-actions"><a class="btn btn-primary btn-arrow" {A('href', 'homeHref')}>{T('nf.home')}</a><a class="btn" {A('href', 'door.0.href')}>IsProfile</a><a class="btn" {A('href', 'door.1.href')}>IsAcademy</a></p>
  </main>
  {footer()}
</body>
</html>
'''


def write(rel, text):
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


if __name__ == '__main__':
    write('index.html', home())
    write('privacy/index.html', privacy())
    write('i18n/es.json', json.dumps(ES, ensure_ascii=False, indent=0))
    write('i18n/en.json', json.dumps(EN, ensure_ascii=False, indent=0))
    write('404.html', not_found())
    write('index_en.html', redirect('/profile/?lang=en', 'IsProfile (English)'))
    write('articles/index.html', redirect('/profile/', 'IsProfile'))
    write('articles/index_en.html', redirect('/profile/?lang=en', 'IsProfile (English)'))
    for page, (target, title) in LEGACY_PAGES.items():
        write(page, redirect(target, title))
    write('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
    write('sitemap.xml', f'''<?xml version="1.0" encoding="UTF-8"?>
<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <sitemap><loc>{SITE}/sitemap-portada.xml</loc><lastmod>{TODAY}</lastmod></sitemap>
  <sitemap><loc>{SITE}/profile/sitemap.xml</loc><lastmod>{TODAY}</lastmod></sitemap>
  <sitemap><loc>{SITE}/academy/sitemap.xml</loc></sitemap>
  <sitemap><loc>{SITE}/game/sitemap.xml</loc></sitemap>
</sitemapindex>
''')
    write('sitemap-portada.xml', f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
  <url>
    <loc>{SITE}/</loc><lastmod>{TODAY}</lastmod>
    <xhtml:link rel="alternate" hreflang="es" href="{SITE}/"/><xhtml:link rel="alternate" hreflang="en" href="{SITE}/?lang=en"/>
  </url>
  <url>
    <loc>{SITE}/?lang=en</loc><lastmod>{TODAY}</lastmod>
    <xhtml:link rel="alternate" hreflang="es" href="{SITE}/"/><xhtml:link rel="alternate" hreflang="en" href="{SITE}/?lang=en"/>
  </url>
</urlset>
''')
    print(f'built portada (es + i18n), 404, redirects, robots and sitemaps (version {VERSION})')
