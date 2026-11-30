<?php /* index.php */ ?>
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Legajos Escolares — Ingreso</title>
  <link rel="stylesheet" href="index.css">
</head>
<body>
  <div class="login-wrap">
    <div class="login-box">
      <h2>📁 Legajos Escolares</h2>
      <p>Ingresá tu nombre y el código de acceso</p>

      <input type="text" id="nombre" placeholder="Tu nombre (ej: Secretaria Turno Mañana)" />
      <input type="password" id="codigo" placeholder="Código de acceso" />
      <button onclick="ingresar()">Ingresar</button>
      <p class="error-msg" id="error"></p>
    </div>
  </div>

  <script type="module">
    import { db } from './firebase.js';
    import { doc, getDoc } from "https://www.gstatic.com/firebasejs/10.12.0/firebase-firestore.js";

    window.ingresar = async function () {
      const nombre = document.getElementById('nombre').value.trim();
      const codigo = document.getElementById('codigo').value.trim();
      const errorEl = document.getElementById('error');
      errorEl.textContent = '';

      if (!nombre || !codigo) {
        errorEl.textContent = 'Completá todos los campos.';
        return;
      }

      try {
        const snap = await getDoc(doc(db, 'config', 'codigos'));
        if (!snap.exists()) { errorEl.textContent = 'Error de configuración.'; return; }

        const data = snap.data();

        if (codigo === data.alumnos) {
          sessionStorage.setItem('secretaria', nombre);
          sessionStorage.setItem('seccion', 'alumnos');
          window.location.href = 'alumnos.php';
        } else if (codigo === data.docentes) {
          sessionStorage.setItem('secretaria', nombre);
          sessionStorage.setItem('seccion', 'docentes');
          window.location.href = 'docentes.php';
        } else {
          errorEl.textContent = 'Código incorrecto.';
        }
      } catch (e) {
        errorEl.textContent = 'Error al conectar con la base de datos.';
        console.error(e);
      }
    };

    document.addEventListener('keydown', e => { if (e.key === 'Enter') window.ingresar(); });
  </script>
</body>
</html>
