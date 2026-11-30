// Main Application - Fixed Version
document.addEventListener('DOMContentLoaded', function() {
    initLoader();
    initAuth();
});

// Global State
let currentUser = null;
let allVideos = [];

// ============================================
// LOADER
// ============================================
function initLoader() {
    setTimeout(() => {
        const loader = document.getElementById('loadingScreen');
        if (loader) {
            loader.style.opacity = '0';
            setTimeout(() => {
                loader.style.display = 'none';
            }, 500);
        }
    }, 2000);
}

// ============================================
// AUTHENTICATION
// ============================================
function initAuth() {
    const tabLogin = document.getElementById('tabLogin');
    const tabRegister = document.getElementById('tabRegister');
    const loginBtn = document.getElementById('loginBtn');
    const registerBtn = document.getElementById('registerBtn');
    const logoutBtn = document.getElementById('logoutBtn');
    const togglePasswords = document.querySelectorAll('.toggle-password');

    // Load saved users
    if (!localStorage.getItem('cubiento_users')) {
        localStorage.setItem('cubiento_users', JSON.stringify([]));
    }

    // Tab switching
    tabLogin.addEventListener('click', function() {
        tabLogin.classList.add('active');
        tabRegister.classList.remove('active');
        document.getElementById('loginForm').classList.remove('hidden');
        document.getElementById('registerForm').classList.add('hidden');
    });

    tabRegister.addEventListener('click', function() {
        tabRegister.classList.add('active');
        tabLogin.classList.remove('active');
        document.getElementById('registerForm').classList.remove('hidden');
        document.getElementById('loginForm').classList.add('hidden');
    });

    // Toggle password visibility
    togglePasswords.forEach(btn => {
        btn.addEventListener('click', function() {
            const input = this.parentElement.querySelector('input');
            const icon = this.querySelector('i');
            if (input.type === 'password') {
                input.type = 'text';
                icon.classList.replace('fa-eye', 'fa-eye-slash');
            } else {
                input.type = 'password';
                icon.classList.replace('fa-eye-slash', 'fa-eye');
            }
        });
    });

    // Password strength
    const regPass = document.getElementById('registerPassword');
    const strengthEl = document.getElementById('passwordStrength');
    if (regPass && strengthEl) {
        regPass.addEventListener('input', function() {
            const p = this.value;
            let s = 0;
            if (p.length >= 6) s++;
            if (p.length >= 8) s++;
            if (/[A-Z]/.test(p)) s++;
            if (/[0-9]/.test(p)) s++;
            if (/[^A-Za-z0-9]/.test(p)) s++;
            strengthEl.classList.remove('weak', 'medium', 'strong');
            if (p.length === 0) {
                strengthEl.querySelector('.strength-text').textContent = 'Seguridad de la contraseña';
            } else if (s <= 2) {
                strengthEl.classList.add('weak');
                strengthEl.querySelector('.strength-text').textContent = 'Débil';
            } else if (s <= 4) {
                strengthEl.classList.add('medium');
                strengthEl.querySelector('.strength-text').textContent = 'Media';
            } else {
                strengthEl.classList.add('strong');
                strengthEl.querySelector('.strength-text').textContent = 'Fuerte';
            }
        });
    }

    // LOGIN
    loginBtn.addEventListener('click', function() {
        const username = document.getElementById('loginUsername').value.trim();
        const password = document.getElementById('loginPassword').value;

        if (!username || !password) {
            showToast('Completá todos los campos');
            return;
        }

        // Demo user
        if (username === 'admin' && password === '123456') {
            currentUser = {
                id: 'demo_admin',
                username: 'admin',
                fullName: 'Administrador',
                email: 'admin@cubiento.com',
                avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=admin&backgroundColor=d32f2f',
                bio: 'Administrador de Que no te falte el cubierto 🔥',
                following: 125,
                followers: 89200,
                likes: 125800
            };
            localStorage.setItem('cubiento_current_user', JSON.stringify(currentUser));
            showApp();
            showToast('¡Bienvenido, Admin!');
            return;
        }

        // Check registered users
        const users = JSON.parse(localStorage.getItem('cubiento_users') || '[]');
        const found = users.find(u => (u.username === username || u.email === username) && u.password === password);

        if (found) {
            currentUser = found;
            localStorage.setItem('cubiento_current_user', JSON.stringify(currentUser));
            showApp();
            showToast('¡Bienvenido, ' + currentUser.username + '!');
        } else {
            showToast('Usuario o contraseña incorrectos');
        }
    });

    // REGISTER
    registerBtn.addEventListener('click', function() {
        const email = document.getElementById('registerEmail').value.trim();
        const username = document.getElementById('registerUsername').value.trim();
        const fullName = document.getElementById('registerName').value.trim();
        const password = document.getElementById('registerPassword').value;
        const birthdate = document.getElementById('registerBirthdate').value;
        const acceptTerms = document.getElementById('acceptTerms').checked;

        if (!email || !username || !fullName || !password || !birthdate) {
            showToast('Completá todos los campos');
            return;
        }

        if (password.length < 6) {
            showToast('La contraseña debe tener al menos 6 caracteres');
            return;
        }

        if (!acceptTerms) {
            showToast('Debés aceptar los términos');
            return;
        }

        if (!/^[a-zA-Z0-9_]+$/.test(username)) {
            showToast('Usuario: solo letras, números y _');
            return;
        }

        const users = JSON.parse(localStorage.getItem('cubiento_users') || '[]');

        if (users.find(u => u.username === username)) {
            showToast('Ese usuario ya existe');
            return;
        }

        if (users.find(u => u.email === email)) {
            showToast('Ese email ya está registrado');
            return;
        }

        const newUser = {
            id: 'user_' + Date.now(),
            username,
            fullName,
            email,
            password,
            birthdate,
            avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=' + username + '&backgroundColor=d32f2f',
            bio: '¡Hola! Soy nuevo en Que no te falte el cubierto 🔥',
            following: 0,
            followers: 0,
            likes: 0,
            createdAt: new Date().toISOString()
        };

        users.push(newUser);
        localStorage.setItem('cubiento_users', JSON.stringify(users));

        currentUser = newUser;
        localStorage.setItem('cubiento_current_user', JSON.stringify(currentUser));

        showApp();
        showToast('¡Cuenta creada exitosamente!');
    });

    // LOGOUT
    logoutBtn.addEventListener('click', function() {
        currentUser = null;
        localStorage.removeItem('cubiento_current_user');
        document.getElementById('appContainer').style.display = 'none';
        document.getElementById('authScreen').style.display = 'flex';
        showToast('Sesión cerrada');
    });

    // Check saved session
    const saved = localStorage.getItem('cubiento_current_user');
    if (saved) {
        currentUser = JSON.parse(saved);
        showApp();
    }
}

// ============================================
// SHOW APP
// ============================================
function showApp() {
    document.getElementById('authScreen').style.display = 'none';
    document.getElementById('appContainer').style.display = 'flex';
    updateUserUI();
    loadSampleVideos();
    initNavigation();
    initVideoUpload();
    initProfile();
    initModals();
    loadVideosToFeed();
    loadTrending();
}

// ============================================
// UPDATE UI
// ============================================
function updateUserUI() {
    if (!currentUser) return;

    const fields = [
        ['sidebarAvatar', 'src', currentUser.avatar],
        ['sidebarUsername', 'text', currentUser.fullName],
        ['sidebarHandle', 'text', '@' + currentUser.username],
        ['profileAvatar', 'src', currentUser.avatar],
        ['profileUsername', 'text', currentUser.fullName],
        ['profileHandle', 'text', '@' + currentUser.username],
        ['profileFollowing', 'text', currentUser.following || 0],
        ['profileFollowers', 'text', currentUser.followers || 0],
        ['profileLikes', 'text', formatNumber(currentUser.likes || 0)],
        ['profileBio', 'text', currentUser.bio || ''],
        ['editAvatarPreview', 'src', currentUser.avatar],
        ['editUsername', 'value', currentUser.username],
        ['editFullName', 'value', currentUser.fullName],
        ['editBio', 'value', currentUser.bio || '']
    ];

    fields.forEach(([id, type, val]) => {
        const el = document.getElementById(id);
        if (el) {
            if (type === 'text') el.textContent = val;
            else if (type === 'value') el.value = val;
            else if (type === 'src') el.src = val;
        }
    });
}

// ============================================
// SAMPLE VIDEOS
// ============================================
function loadSampleVideos() {
    const stored = localStorage.getItem('cubiento_videos');
    if (stored) {
        allVideos = JSON.parse(stored);
    }

    if (allVideos.length === 0) {
        allVideos = [
            {
                id: 'sample_1',
                userId: 'sample1',
                username: 'quenotefalteelcub',
                userFullName: 'Que no te falte el cubierto',
                userAvatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=cubiento&backgroundColor=d32f2f',
                title: '¿Siempre te falta un plato?',
                description: '¡No más pedir prestado! 🔥 Tenemos todo para tu cocina con los mejores precios',
                hashtags: ['#Cocina', '#Utensilios', '#EnvíoGratis'],
                category: 'cocina',
                videoUrl: createSampleVideo('#D32F2F', '🍳 ¿Te pasa que siempre falta un plato?'),
                likes: 125800,
                comments: 8400,
                shares: 32100,
                views: 450000,
                liked: false,
                bookmarked: false,
                createdAt: '2026-08-20T10:00:00Z'
            },
            {
                id: 'sample_2',
                userId: 'sample2',
                username: 'recetas_rapidas',
                userFullName: 'Recetas Rápidas',
                userAvatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=recetas&backgroundColor=4caf50',
                title: 'Pasta en 10 minutos',
                description: 'La receta más fácil y deliciosa para el almuerzo 🍝',
                hashtags: ['#Recetas', '#Pasta', '#Fácil'],
                category: 'recetas',
                videoUrl: createSampleVideo('#4CAF50', '🍝 Pasta en 10 minutos'),
                likes: 89200,
                comments: 6500,
                shares: 25300,
                views: 320000,
                liked: false,
                bookmarked: false,
                createdAt: '2026-08-19T14:30:00Z'
            },
            {
                id: 'sample_3',
                userId: 'sample3',
                username: 'chef_juan',
                userFullName: 'Chef Juan',
                userAvatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=chef&backgroundColor=2196f3',
                title: 'Tip de cuchillos profesionales',
                description: 'Así cuidás tus cuchillos para que duren toda la vida 🔪',
                hashtags: ['#Cuchillos', '#Chef', '#Tips'],
                category: 'tutorial',
                videoUrl: createSampleVideo('#2196F3', '🔪 Tips de cuchillos'),
                likes: 45600,
                comments: 3200,
                shares: 12800,
                views: 180000,
                liked: false,
                bookmarked: false,
                createdAt: '2026-08-18T09:15:00Z'
            },
            {
                id: 'sample_4',
                userId: 'sample4',
                username: 'ofertas_cocina',
                userFullName: 'Ofertas Cocina',
                userAvatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=ofertas&backgroundColor=9c27b0',
                title: '¡SORTEO! Juego completo',
                description: '🎁 Comentá "QUIERO" y ganá un juego de cocina completo',
                hashtags: ['#Sorteo', '#Regalo', '#Gratis'],
                category: 'ofertas',
                videoUrl: createSampleVideo('#9C27B0', '🎁 ¡SORTEO!'),
                likes: 258900,
                comments: 56200,
                shares: 121500,
                views: 890000,
                liked: false,
                bookmarked: false,
                createdAt: '2026-08-17T18:45:00Z'
            }
        ];
        saveVideos();
    }
}

function createSampleVideo(color, text) {
    // Create a canvas-based video placeholder
    const canvas = document.createElement('canvas');
    canvas.width = 360;
    canvas.height = 640;
    const ctx = canvas.getContext('2d');

    // Background gradient
    const gradient = ctx.createLinearGradient(0, 0, 0, 640);
    gradient.addColorStop(0, color);
    gradient.addColorStop(1, '#000000');
    ctx.fillStyle = gradient;
    ctx.fillRect(0, 0, 360, 640);

    // Text
    ctx.fillStyle = 'white';
    ctx.font = 'bold 24px Inter, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText(text, 180, 320);

    // Play button
    ctx.beginPath();
    ctx.arc(180, 400, 40, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(255,255,255,0.3)';
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(170, 380);
    ctx.lineTo(170, 420);
    ctx.lineTo(200, 400);
    ctx.fillStyle = 'white';
    ctx.fill();

    return canvas.toDataURL('video/mp4');
}

function saveVideos() {
    localStorage.setItem('cubiento_videos', JSON.stringify(allVideos));
}

// ============================================
// NAVIGATION
// ============================================
function initNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    const pages = document.querySelectorAll('.page');

    navItems.forEach(item => {
        item.addEventListener('click', function(e) {
            e.preventDefault();
            const page = this.dataset.page;

            navItems.forEach(n => n.classList.remove('active'));
            this.classList.add('active');

            pages.forEach(p => p.classList.remove('active'));
            const target = document.getElementById(page + 'Page');
            if (target) target.classList.add('active');

            if (page === 'explore') loadExplorePage();
            if (page === 'profile') loadProfilePage();
        });
    });

    // Feed tabs
    document.querySelectorAll('.tabs .tab').forEach(tab => {
        tab.addEventListener('click', function() {
            document.querySelectorAll('.tabs .tab').forEach(t => t.classList.remove('active'));
            this.classList.add('active');
        });
    });

    // Profile tabs
    document.querySelectorAll('.profile-tab').forEach(tab => {
        tab.addEventListener('click', function() {
            document.querySelectorAll('.profile-tab').forEach(t => t.classList.remove('active'));
            this.classList.add('active');
            loadProfilePage();
        });
    });

    // Category buttons
    document.querySelectorAll('.category-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            document.querySelectorAll('.category-btn').forEach(b => b.classList.remove('active'));
            this.classList.add('active');
        });
    });
}

// ============================================
// VIDEO FEED
// ============================================
function loadVideosToFeed() {
    const feed = document.getElementById('videoFeed');
    if (!feed) return;

    feed.innerHTML = allVideos.map(v => createVideoCard(v)).join('');
    attachVideoEvents();
}

function createVideoCard(video) {
    const tags = (video.hashtags || []).map(h => `<span class="hashtag">${h}</span>`).join('');
    const isOwn = currentUser && video.userId === currentUser.id;

    return `
        <div class="video-card" data-id="${video.id}">
            <div class="video-container">
                <div class="video-wrapper">
                    <video src="${video.videoUrl}" loop muted playsinline preload="metadata"></video>
                    <div class="video-overlay">
                        <div class="play-btn"><i class="fas fa-play"></i></div>
                    </div>
                </div>

                <div class="video-sidebar">
                    <div class="sidebar-item ${video.liked ? 'liked' : ''}" data-action="like" data-id="${video.id}">
                        <div class="item-icon"><i class="fas fa-heart"></i></div>
                        <span class="item-count">${formatNumber(video.likes)}</span>
                    </div>
                    <div class="sidebar-item" data-action="comment" data-id="${video.id}">
                        <div class="item-icon"><i class="fas fa-comment-dots"></i></div>
                        <span class="item-count">${formatNumber(video.comments)}</span>
                    </div>
                    <div class="sidebar-item ${video.bookmarked ? 'bookmarked' : ''}" data-action="bookmark" data-id="${video.id}">
                        <div class="item-icon"><i class="fas fa-bookmark"></i></div>
                        <span class="item-count">${formatNumber(video.shares)}</span>
                    </div>
                    <div class="sidebar-item" data-action="share" data-id="${video.id}">
                        <div class="item-icon"><i class="fas fa-share"></i></div>
                        <span class="item-count">${formatNumber(video.shares)}</span>
                    </div>
                </div>

                <div class="video-info">
                    <div class="user-row">
                        <img src="${video.userAvatar}" alt="" onerror="this.src='https://api.dicebear.com/7.x/avataaars/svg?seed=default'">
                        <div class="user-details">
                            <span class="username">@${video.username}</span>
                            <span class="user-handle">${video.userFullName}</span>
                        </div>
                        ${!isOwn ? `<button class="follow-btn" data-user="${video.userId}">Seguir</button>` : ''}
                    </div>
                    <p class="description">${video.description || video.title}</p>
                    <div class="hashtags">${tags}</div>
                    <div class="music-info">
                        <i class="fas fa-music"></i>
                        <span>Sonido original - @${video.username}</span>
                    </div>
                </div>
            </div>
        </div>
    `;
}

function attachVideoEvents() {
    // Play/Pause on click
    document.querySelectorAll('.video-wrapper').forEach(wrapper => {
        wrapper.onclick = function(e) {
            if (e.target.closest('.sidebar-item')) return;
            const vid = this.querySelector('video');
            if (vid.paused) {
                document.querySelectorAll('.video-wrapper video').forEach(v => { if (v !== vid) v.pause(); });
                vid.play();
                this.querySelector('.play-btn i').className = 'fas fa-pause';
            } else {
                vid.pause();
                this.querySelector('.play-btn i').className = 'fas fa-play';
            }
        };
    });

    // Sidebar actions
    document.querySelectorAll('.video-sidebar .sidebar-item').forEach(item => {
        item.onclick = function(e) {
            e.stopPropagation();
            const action = this.dataset.action;
            const vidId = this.dataset.id;
            const countEl = this.querySelector('.item-count');

            if (action === 'like') {
                const vid = allVideos.find(v => v.id === vidId);
                if (vid) {
                    vid.liked = !vid.liked;
                    vid.likes += vid.liked ? 1 : -1;
                    this.classList.toggle('liked');
                    countEl.textContent = formatNumber(vid.likes);
                    saveVideos();
                }
            } else if (action === 'bookmark') {
                const vid = allVideos.find(v => v.id === vidId);
                if (vid) {
                    vid.bookmarked = !vid.bookmarked;
                    this.classList.toggle('bookmarked');
                    saveVideos();
                    showToast(vid.bookmarked ? '¡Guardado!' : 'Eliminado');
                }
            } else if (action === 'share') {
                const vid = allVideos.find(v => v.id === vidId);
                if (vid) {
                    vid.shares++;
                    countEl.textContent = formatNumber(vid.shares);
                    saveVideos();
                }
                showToast('¡Link copiado!');
            } else if (action === 'comment') {
                showToast('Comentarios próximamente');
            }
        };
    });

    // Follow buttons
    document.querySelectorAll('.follow-btn').forEach(btn => {
        btn.onclick = function(e) {
            e.stopPropagation();
            if (this.textContent === 'Seguir') {
                this.textContent = 'Siguiendo';
                this.classList.add('following');
                showToast('¡Siguiendo!');
            } else {
                this.textContent = 'Seguir';
                this.classList.remove('following');
            }
        };
    });
}

// ============================================
// EXPLORE PAGE
// ============================================
function loadExplorePage() {
    const grid = document.getElementById('exploreGrid');
    if (!grid) return;

    grid.innerHTML = allVideos.map(v => `
        <div class="explore-item">
            <video src="${v.videoUrl}" muted></video>
            <div class="overlay">
                <div class="title">${v.title}</div>
                <div class="views"><i class="fas fa-play"></i> ${formatNumber(v.views)}</div>
            </div>
        </div>
    `).join('');
}

// ============================================
// PROFILE PAGE
// ============================================
function loadProfilePage() {
    const grid = document.getElementById('profileVideos');
    if (!grid || !currentUser) return;

    const userVids = allVideos.filter(v => v.userId === currentUser.id);

    if (userVids.length === 0) {
        grid.innerHTML = `
            <div style="grid-column:1/-1;text-align:center;padding:60px 20px;color:var(--text-muted)">
                <i class="fas fa-video" style="font-size:48px;margin-bottom:16px;display:block"></i>
                <h3>Aún no tenés videos</h3>
                <p>Creá tu primer video en "Crear"</p>
            </div>
        `;
        return;
    }

    grid.innerHTML = userVids.map(v => `
        <div class="video-thumb">
            <video src="${v.videoUrl}" muted></video>
            <div class="overlay">
                <div class="views"><i class="fas fa-play"></i> ${formatNumber(v.views)}</div>
            </div>
        </div>
    `).join('');
}

// ============================================
// VIDEO UPLOAD
// ============================================
function initVideoUpload() {
    const zone = document.getElementById('uploadZone');
    const input = document.getElementById('videoUpload');
    const form = document.getElementById('createForm');
    const preview = document.getElementById('previewVideo');
    const cancelBtn = document.getElementById('cancelUpload');
    const publishBtn = document.getElementById('publishVideo');

    if (!zone || !input) return;

    let currentFile = null;

    zone.onclick = () => input.click();

    zone.ondragover = (e) => { e.preventDefault(); zone.style.borderColor = 'var(--primary)'; };
    zone.ondragleave = () => { zone.style.borderColor = ''; };
    zone.ondrop = (e) => {
        e.preventDefault();
        zone.style.borderColor = '';
        if (e.dataTransfer.files[0]?.type.startsWith('video/')) handleFile(e.dataTransfer.files[0]);
    };

    input.onchange = function() {
        if (this.files[0]) handleFile(this.files[0]);
    };

    function handleFile(file) {
        currentFile = file;
        preview.src = URL.createObjectURL(file);
        zone.classList.add('hidden');
        form.classList.remove('hidden');
    }

    cancelBtn.onclick = () => {
        zone.classList.remove('hidden');
        form.classList.add('hidden');
        preview.src = '';
        currentFile = null;
        document.getElementById('videoTitle').value = '';
        document.getElementById('videoDescription').value = '';
        document.getElementById('videoHashtags').value = '';
    };

    publishBtn.onclick = () => {
        const title = document.getElementById('videoTitle').value.trim();
        const desc = document.getElementById('videoDescription').value.trim();
        const tags = document.getElementById('videoHashtags').value.trim();
        const cat = document.getElementById('videoCategory').value;

        if (!title) { showToast('Agregá un título'); return; }
        if (!currentFile) { showToast('Subí un video'); return; }

        const newVideo = {
            id: 'user_' + Date.now(),
            userId: currentUser.id,
            username: currentUser.username,
            userFullName: currentUser.fullName,
            userAvatar: currentUser.avatar,
            title,
            description: desc,
            hashtags: tags.split(' ').filter(h => h.startsWith('#')),
            category: cat,
            videoUrl: URL.createObjectURL(currentFile),
            likes: 0,
            comments: 0,
            shares: 0,
            views: 0,
            liked: false,
            bookmarked: false,
            createdAt: new Date().toISOString()
        };

        allVideos.unshift(newVideo);
        saveVideos();
        loadVideosToFeed();

        // Reset
        zone.classList.remove('hidden');
        form.classList.add('hidden');
        preview.src = '';
        currentFile = null;
        document.getElementById('videoTitle').value = '';
        document.getElementById('videoDescription').value = '';
        document.getElementById('videoHashtags').value = '';
        document.getElementById('titleCount').textContent = '0';
        document.getElementById('descCount').textContent = '0';

        // Go to feed
        document.querySelector('.nav-item[data-page="feed"]').click();
        showToast('¡Video publicado!');
    };

    // Character counters
    const titleInput = document.getElementById('videoTitle');
    const descInput = document.getElementById('videoDescription');
    if (titleInput) titleInput.oninput = () => { document.getElementById('titleCount').textContent = titleInput.value.length; };
    if (descInput) descInput.oninput = () => { document.getElementById('descCount').textContent = descInput.value.length; };

    // Hashtag suggestions
    document.querySelectorAll('.suggested-tag').forEach(tag => {
        tag.onclick = () => {
            const inp = document.getElementById('videoHashtags');
            inp.value += (inp.value ? ' ' : '') + tag.textContent;
        };
    });

    // Thumbnail buttons
    document.querySelectorAll('.thumbnail-btn').forEach(btn => {
        btn.onclick = () => {
            document.querySelectorAll('.thumbnail-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
        };
    });
}

// ============================================
// PROFILE EDIT
// ============================================
function initProfile() {
    const editBtn = document.getElementById('editProfileBtn');
    const modal = document.getElementById('editProfileModal');
    const cancelBtn = document.getElementById('cancelEdit');
    const saveBtn = document.getElementById('saveProfile');
    const photoBtn = document.getElementById('changePhotoBtn');
    const avatarInput = document.getElementById('avatarUpload');

    if (!editBtn) return;

    editBtn.onclick = () => modal.classList.add('show');
    cancelBtn.onclick = () => modal.classList.remove('show');

    saveBtn.onclick = () => {
        currentUser.username = document.getElementById('editUsername').value.trim();
        currentUser.fullName = document.getElementById('editFullName').value.trim();
        currentUser.bio = document.getElementById('editBio').value.trim();
        localStorage.setItem('cubiento_current_user', JSON.stringify(currentUser));

        const users = JSON.parse(localStorage.getItem('cubiento_users') || '[]');
        const idx = users.findIndex(u => u.id === currentUser.id);
        if (idx !== -1) {
            users[idx] = currentUser;
            localStorage.setItem('cubiento_users', JSON.stringify(users));
        }

        updateUserUI();
        modal.classList.remove('show');
        showToast('Perfil actualizado');
    };

    photoBtn.onclick = () => avatarInput.click();

    avatarInput.onchange = function() {
        if (this.files[0]) {
            const reader = new FileReader();
            reader.onload = (e) => {
                currentUser.avatar = e.target.result;
                localStorage.setItem('cubiento_current_user', JSON.stringify(currentUser));
                updateUserUI();
                showToast('Foto actualizada');
            };
            reader.readAsDataURL(this.files[0]);
        }
    };
}

// ============================================
// MODALS
// ============================================
function initModals() {
    document.querySelectorAll('.modal-close').forEach(btn => {
        btn.onclick = () => btn.closest('.modal').classList.remove('show');
    });

    document.querySelectorAll('.modal').forEach(modal => {
        modal.onclick = (e) => { if (e.target === modal) modal.classList.remove('show'); };
    });

    // Nav arrows
    document.getElementById('prevVideo')?.addEventListener('click', () => {
        const feed = document.getElementById('videoFeed');
        feed.scrollBy({ top: -window.innerHeight, behavior: 'smooth' });
    });

    document.getElementById('nextVideo')?.addEventListener('click', () => {
        const feed = document.getElementById('videoFeed');
        feed.scrollBy({ top: window.innerHeight, behavior: 'smooth' });
    });
}

// ============================================
// TRENDING SIDEBAR
// ============================================
function loadTrending() {
    const list = document.getElementById('trendingList');
    if (!list) return;

    const trending = [
        { tag: '#CocinaCasera', views: '45.2M' },
        { tag: '#RecetasFáciles', views: '32.8M' },
        { tag: '#ComidaArgentina', views: '28.5M' },
        { tag: '#TipsDeCocina', views: '18.9M' },
        { tag: '#Utensilios', views: '12.3M' }
    ];

    list.innerHTML = trending.map((t, i) => `
        <div class="trending-item">
            <span class="trending-rank">${i + 1}</span>
            <div class="trending-info">
                <span class="trending-tag">${t.tag}</span>
                <span class="trending-views">${t.views} vistas</span>
            </div>
        </div>
    `).join('');

    // Suggested accounts
    const suggested = document.getElementById('suggestedList');
    if (!suggested) return;

    const accounts = [
        { name: 'Recetas Fáciles', handle: '@recetasfaciles', avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=recetas&backgroundColor=ff9800' },
        { name: 'Chef Juan', handle: '@chef_juan', avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=chef&backgroundColor=2196f3' },
        { name: 'Ofertas Cocina', handle: '@ofertas_cocina', avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=ofertas&backgroundColor=9c27b0' }
    ];

    suggested.innerHTML = accounts.map(a => `
        <div class="suggested-account">
            <img src="${a.avatar}" alt="" onerror="this.src='https://api.dicebear.com/7.x/avataaars/svg?seed=default'">
            <div class="suggested-info">
                <span class="suggested-name">${a.name}</span>
                <span class="suggested-handle">${a.handle}</span>
            </div>
            <button class="follow-btn">Seguir</button>
        </div>
    `).join('');

    // Attach follow events
    suggested.querySelectorAll('.follow-btn').forEach(btn => {
        btn.onclick = function() {
            if (this.textContent === 'Seguir') {
                this.textContent = 'Siguiendo';
                this.classList.add('following');
                showToast('¡Siguiendo!');
            } else {
                this.textContent = 'Seguir';
                this.classList.remove('following');
            }
        };
    });
}

// ============================================
// UTILITIES
// ============================================
function formatNumber(n) {
    if (n >= 1000000) return (n / 1000000).toFixed(1) + 'M';
    if (n >= 1000) return (n / 1000).toFixed(1) + 'K';
    return n.toString();
}

function showToast(msg) {
    const toast = document.getElementById('toast');
    const text = document.getElementById('toastMessage');
    if (!toast || !text) return;
    text.textContent = msg;
    toast.classList.add('show');
    clearTimeout(toast._timer);
    toast._timer = setTimeout(() => toast.classList.remove('show'), 3000);
}

console.log('🍳 Que no te falte el cubierto loaded!');
