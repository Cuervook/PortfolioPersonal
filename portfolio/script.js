document.addEventListener('DOMContentLoaded', () => {
    const book = document.querySelector('.book-open');
    const cover = document.querySelector('.book-cover-front');
    const backCover = document.querySelector('.book-cover-back');
    const pageContainer = document.querySelector('.book-pages');
    const title = document.querySelector('.book-title');

    /* Los proyectos van antes de tecnologías, ordenados por fecha (data-date) */
    const firstTech = pageContainer.querySelector('.page-3');
    Array.from(pageContainer.querySelectorAll('[data-date]'))
        .sort((a, b) => a.dataset.date.localeCompare(b.dataset.date))
        .forEach(page => pageContainer.insertBefore(page, firstTech));

    const pages = Array.from(document.querySelectorAll('.book-page'));
    const previous = document.getElementById('previous');
    const next = document.getElementById('next');
    const status = document.getElementById('page-status');
    const chapterNumber = document.getElementById('chapter-number');
    const chapterTitle = document.getElementById('chapter-title');
    const chapterDescription = document.getElementById('chapter-description');
    const xpFill = document.getElementById('xp-fill');
    const xpLabel = document.getElementById('xp-label');
    const navProgress = document.getElementById('nav-progress-fill');
    const hudSector = document.getElementById('hud-sector');

    const chapters = [
        ['Sobre mí', 'Una presentación de mi formación, intereses y objetivos.'],
        ['Mi recorrido', 'Siete años de formación: del taller al desarrollo y los proyectos anuales.'],
        ['SRIEC-360', 'Abril 2026 · Alertas biométricas y consola de control Python.'],
        ['Legajos escolares', 'Gestión web de legajos con Firebase.'],
        ['FLOW IA', 'Agosto 2026 · Asistente híbrido con control de PC, memoria y PWA.'],
        ['Que no te falte el cubierto', 'Agosto 2026 · Web app de videos con localStorage.'],
        ['Soporte técnico', 'Reparación, bypass y cambio de módulos y baterías.'],
        ['Forrajeria Mis Viejos', 'Noviembre 2026 · Catálogo, inventario y pedidos sin backend.'],
        ['TOTEM', 'Sep / nov 2026 · Del monumento interactivo a la cara parlante.'],
        ['Herramientas', 'Tecnologías y conocimientos que fui incorporando.'],
        ['Experiencias', 'Algunos de los logros que marcaron mi camino.'],
        ['Más allá del código', 'La música y otras actividades que también me representan.'],
        ['Hablemos', 'Un espacio para conectar y compartir nuevas ideas.']
    ];

    let current = -1;
    let turning = false;
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

    /* ---------- Efectos ambientales ---------- */
    function createParticles() {
        if (reducedMotion.matches) return;
        const container = document.getElementById('particles');
        const total = window.innerWidth < 620 ? 18 : 40;
        for (let i = 0; i < total; i++) {
            const dot = document.createElement('i');
            dot.style.left = `${Math.random() * 100}%`;
            const size = 2 + Math.random() * 3;
            dot.style.width = `${size}px`;
            dot.style.height = `${size}px`;
            dot.style.animationDuration = `${9 + Math.random() * 14}s`;
            dot.style.animationDelay = `${Math.random() * 18}s`;
            container.appendChild(dot);
        }
    }

    /* Brillo que sigue al mouse sobre la portada */
    cover.addEventListener('mousemove', event => {
        const rect = cover.getBoundingClientRect();
        cover.style.setProperty('--mx', `${((event.clientX - rect.left) / rect.width) * 100}%`);
        cover.style.setProperty('--my', `${((event.clientY - rect.top) / rect.height) * 100}%`);
    });
    cover.addEventListener('mouseleave', () => {
        cover.style.setProperty('--mx', '50%');
        cover.style.setProperty('--my', '40%');
    });

    function glitch() {
        if (reducedMotion.matches) return;
        title.classList.add('glitching');
        setTimeout(() => title.classList.remove('glitching'), 420);
    }

    /* ---------- Navegación ---------- */
    function showPage(index) {
        if (turning || index < -1 || index > pages.length || index === current) return;
        const old = current;

        if (old >= 0 && old < pages.length && index >= 0 && index < pages.length) {
            const forward = index > old;
            const leaf = document.createElement('div');
            /* Con "reducir movimiento" se usa un giro más corto, pero nunca se omite */
            leaf.className = `turning-leaf ${forward ? 'forward' : 'backward'}${reducedMotion.matches ? ' soft' : ''}`;
            leaf.setAttribute('aria-hidden', 'true');
            const front = document.createElement('div');
            front.className = 'leaf-front';
            front.innerHTML = (forward ? pages[old] : pages[index]).innerHTML;
            front.querySelectorAll('a, button, input, textarea').forEach(el => el.removeAttribute('href'));
            const back = document.createElement('div');
            back.className = 'leaf-back';
            leaf.append(front, back);
            pageContainer.appendChild(leaf);
            turning = true;
            leaf.addEventListener('animationend', () => {
                leaf.remove();
                turning = false;
            }, { once: true });
        }

        pages.forEach(page => {
            page.classList.remove('active', 'exit-left', 'exit-right');
            page.setAttribute('inert', '');
            page.setAttribute('aria-hidden', 'true');
        });

        current = index;
        const isBack = current === pages.length;
        book.classList.toggle('opened', current >= 0 && !isBack);
        book.classList.toggle('show-back', isBack);
        cover.tabIndex = current >= 0 ? -1 : 0;
        cover.setAttribute('aria-hidden', current >= 0 ? 'true' : 'false');
        backCover.toggleAttribute('inert', !isBack);
        backCover.setAttribute('aria-hidden', String(!isBack));

        if (current >= 0 && !isBack) {
            const pct = Math.round(((current + 1) / pages.length) * 100);
            chapterNumber.textContent = String(current + 1).padStart(2, '0');
            chapterTitle.textContent = chapters[current][0];
            chapterDescription.textContent = chapters[current][1];
            xpFill.style.width = `${pct}%`;
            xpLabel.textContent = `${pct}%`;
            hudSector.textContent = `SECTOR: ${chapters[current][0].toUpperCase()}`;
            pages[current].classList.add('active');
            pages[current].removeAttribute('inert');
            pages[current].setAttribute('aria-hidden', 'false');
            pages[current].scrollTop = 0;
            glitch();
        } else {
            xpFill.style.width = isBack ? '100%' : '0%';
            xpLabel.textContent = isBack ? '100%' : '0%';
            hudSector.textContent = isBack ? 'SECTOR: CREDITS' : 'SECTOR: MENÚ PRINCIPAL';
        }

        navProgress.style.width = current === -1 ? '0%' : isBack ? '100%' : `${Math.round(((current + 1) / pages.length) * 100)}%`;
        previous.disabled = current === -1;
        next.disabled = isBack;
        next.querySelector('span').textContent = current === -1 ? 'ABRIR LIBRO' : current === pages.length - 1 ? 'CERRAR LIBRO' : 'SIGUIENTE';
        status.textContent = current === -1 ? 'Portada' : isBack ? 'Contratapa' : `Página ${current + 1} de ${pages.length}`;
    }

    pages.forEach(page => {
        page.setAttribute('inert', '');
        page.setAttribute('aria-hidden', 'true');
    });
    previous.disabled = true;

    cover.addEventListener('click', () => showPage(0));
    previous.addEventListener('click', () => showPage(current - 1));
    next.addEventListener('click', () => showPage(current + 1));

    document.addEventListener('keydown', event => {
        if (/INPUT|TEXTAREA|SELECT/.test(event.target.tagName)) return;
        if (event.key === 'ArrowRight' || event.key === 'Enter') showPage(current + 1);
        if (event.key === 'ArrowLeft') showPage(current - 1);
        if (event.key === 'Escape') showPage(-1);
    });

    createParticles();
});
