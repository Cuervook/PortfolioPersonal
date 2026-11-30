<?php /* legajo.php */ ?>
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Legajo</title>
  <link rel="stylesheet" href="legajo.css">
</head>
<body>

<nav>
  <h1 id="nav-titulo">📁 Legajo</h1>
  <span id="nav-user"></span>
  <button onclick="salir()">Salir</button>
</nav>

<div class="legajo-wrap">
  <div class="legajo-card" id="legajo-card">
    <p style="text-align:center;color:#888;padding:40px">Cargando legajo...</p>
  </div>
</div>

<div class="toast" id="toast"></div>

<script type="module">
  import { db, storage } from './firebase.js';
  import {
    doc, getDoc, updateDoc, deleteDoc
  } from "https://www.gstatic.com/firebasejs/10.12.0/firebase-firestore.js";
  import {
    ref, uploadBytes, getDownloadURL, deleteObject
  } from "https://www.gstatic.com/firebasejs/10.12.0/firebase-storage.js";

  const secretaria = sessionStorage.getItem('secretaria');
  const seccion    = sessionStorage.getItem('seccion');
  if (!secretaria) { window.location.href = 'index.php'; }
  document.getElementById('nav-user').textContent = secretaria;

  const params = new URLSearchParams(location.search);
  const tipo   = params.get('tipo');
  const id     = params.get('id');

  if (tipo !== seccion) { window.location.href = 'index.php'; }

  document.getElementById('nav-titulo').textContent =
    tipo === 'alumnos' ? '📁 Legajo de Alumno' : '📁 Legajo de Docente';

  let datosActuales = {};

  const camposAlumno = [
    { key: 'apellido',      label: 'Apellido',            tipo: 'text' },
    { key: 'nombre',        label: 'Nombre',              tipo: 'text' },
    { key: 'dni',           label: 'DNI',                 tipo: 'text' },
    { key: 'fechaNac',      label: 'Fecha de Nacimiento', tipo: 'date' },
    { key: 'curso',         label: 'Curso',               tipo: 'text' },
    { key: 'turno',         label: 'Turno',               tipo: 'text', placeholder: 'Mañana / Tarde' },
    { key: 'domicilio',     label: 'Domicilio',           tipo: 'text' },
    { key: 'telefono',      label: 'Teléfono',            tipo: 'text' },
    { key: 'email',         label: 'Email',               tipo: 'email' },
    { key: 'tutor',         label: 'Tutor / Responsable', tipo: 'text' },
    { key: 'telTutor',      label: 'Tel. Tutor',          tipo: 'text' },
    { key: 'observaciones', label: 'Observaciones',       tipo: 'textarea', full: true },
  ];

  const camposDocente = [
    { key: 'apellido',      label: 'Apellido',            tipo: 'text' },
    { key: 'nombre',        label: 'Nombre',              tipo: 'text' },
    { key: 'dni',           label: 'DNI',                 tipo: 'text' },
    { key: 'fechaNac',      label: 'Fecha de Nacimiento', tipo: 'date' },
    { key: 'materia',       label: 'Materia / Área',      tipo: 'text' },
    { key: 'turno',         label: 'Turno',               tipo: 'text', placeholder: 'Mañana / Tarde' },
    { key: 'domicilio',     label: 'Domicilio',           tipo: 'text' },
    { key: 'telefono',      label: 'Teléfono',            tipo: 'text' },
    { key: 'email',         label: 'Email',               tipo: 'email' },
    { key: 'titulo',        label: 'Título',              tipo: 'text' },
    { key: 'legajoNum',     label: 'N° de Legajo',        tipo: 'text' },
    { key: 'observaciones', label: 'Observaciones',       tipo: 'textarea', full: true },
  ];

  const campos = tipo === 'alumnos' ? camposAlumno : camposDocente;

  async function cargar() {
    const snap = await getDoc(doc(db, tipo, id));
    if (!snap.exists()) {
      document.getElementById('legajo-card').innerHTML = '<p style="color:#e74c3c;padding:30px">Legajo no encontrado.</p>';
      return;
    }
    datosActuales = snap.data();
    renderLegajo();
  }

  function renderLegajo() {
    const d = datosActuales;
    const fotos = d.fotos || [];

    const camposHTML = campos.map(c => `
      <div class="campo" style="${c.full ? 'grid-column:1/-1' : ''}">
        <label>${c.label}</label>
        ${c.tipo === 'textarea'
          ? `<textarea id="f-${c.key}">${d[c.key] || ''}</textarea>`
          : `<input type="${c.tipo}" id="f-${c.key}" value="${d[c.key] || ''}" placeholder="${c.placeholder || ''}" />`
        }
      </div>
    `).join('');

    const fotosHTML = fotos.map((f, i) => `
      <div class="img-item">
        <img src="${f.url}" alt="Imagen ${i+1}" />
        <div class="img-actions">
          <button class="btn-download" onclick="descargarImg('${f.url}','${f.nombre}')">⬇ Descargar</button>
          <button class="btn-print"    onclick="imprimirImg('${f.url}')">🖨 Imprimir</button>
          <button class="btn-del-img"  onclick="eliminarFoto(${i})">✕</button>
        </div>
      </div>
    `).join('');

    document.getElementById('legajo-card').innerHTML = `
      <div class="legajo-header">
        <img src="${fotos[0]?.url || 'https://ui-avatars.com/api/?name=' + encodeURIComponent((d.nombre||'?')+' '+(d.apellido||'')) + '&size=110&background=1a3a5c&color=fff'}" alt="foto" id="foto-principal" />
        <div>
          <h2>${d.apellido || ''}, ${d.nombre || ''}</h2>
          <p>${tipo === 'alumnos' ? (d.curso || '') : (d.materia || '')} ${d.turno ? '· Turno ' + d.turno : ''}</p>
        </div>
      </div>

      <div class="legajo-section">
        <h3>Datos personales</h3>
        <div class="campo-grid">${camposHTML}</div>
      </div>

      <div class="legajo-section">
        <h3>Imágenes del legajo</h3>
        <div class="imgs-grid" id="imgs-grid">${fotosHTML}</div>
        <label class="upload-area">
          📎 Subir imagen(es)
          <input type="file" accept="image/*" multiple onchange="subirFotos(this.files)" />
        </label>
      </div>

      <div class="legajo-actions">
        <button class="btn-save"   onclick="guardar()">💾 Guardar cambios</button>
        <button class="btn-back"   onclick="volver()">← Volver</button>
        <button class="btn-delete" onclick="eliminarLegajo()">🗑 Eliminar legajo</button>
      </div>
    `;
  }

  window.guardar = async function () {
    const actualizado = {};
    campos.forEach(c => {
      const el = document.getElementById('f-' + c.key);
      if (el) actualizado[c.key] = el.value.trim();
    });
    actualizado.fotos = datosActuales.fotos || [];
    await updateDoc(doc(db, tipo, id), actualizado);
    datosActuales = { ...datosActuales, ...actualizado };
    mostrarToast('Legajo guardado correctamente.');
    renderLegajo();
  };

  window.subirFotos = async function (files) {
    mostrarToast('Subiendo imágenes...');
    const fotos = datosActuales.fotos || [];
    for (const file of files) {
      const storageRef = ref(storage, `${tipo}/${id}/${Date.now()}_${file.name}`);
      await uploadBytes(storageRef, file);
      const url = await getDownloadURL(storageRef);
      fotos.push({ url, nombre: file.name, path: storageRef.fullPath });
    }
    datosActuales.fotos = fotos;
    await updateDoc(doc(db, tipo, id), { fotos });
    mostrarToast('Imágenes subidas.');
    renderLegajo();
  };

  window.eliminarFoto = async function (idx) {
    if (!confirm('¿Eliminar esta imagen?')) return;
    const fotos = datosActuales.fotos || [];
    const foto  = fotos[idx];
    if (foto?.path) {
      try { await deleteObject(ref(storage, foto.path)); } catch {}
    }
    fotos.splice(idx, 1);
    datosActuales.fotos = fotos;
    await updateDoc(doc(db, tipo, id), { fotos });
    mostrarToast('Imagen eliminada.');
    renderLegajo();
  };

  window.descargarImg = function (url, nombre) {
    const a = document.createElement('a');
    a.href = url;
    a.download = nombre || 'imagen.jpg';
    a.target = '_blank';
    a.click();
  };

  window.imprimirImg = function (url) {
    const win = window.open('', '_blank');
    win.document.write(`
      <html><body style="margin:0;display:flex;justify-content:center;align-items:center;min-height:100vh">
        <img src="${url}" style="max-width:100%;max-height:100vh" onload="window.print();window.close()" />
      </body></html>
    `);
    win.document.close();
  };

  window.eliminarLegajo = async function () {
    if (!confirm('¿Eliminar este legajo permanentemente?')) return;
    const fotos = datosActuales.fotos || [];
    for (const f of fotos) {
      if (f.path) try { await deleteObject(ref(storage, f.path)); } catch {}
    }
    await deleteDoc(doc(db, tipo, id));
    mostrarToast('Legajo eliminado.');
    setTimeout(volver, 1200);
  };

  window.volver = function () {
    window.location.href = tipo === 'alumnos' ? 'alumnos.php' : 'docentes.php';
  };

  window.salir = function () {
    sessionStorage.clear();
    window.location.href = 'index.php';
  };

  function mostrarToast(msg, error = false) {
    const t = document.getElementById('toast');
    t.textContent = msg;
    t.className = 'toast show' + (error ? ' error' : '');
    setTimeout(() => t.className = 'toast', 2800);
  }

  cargar();
</script>
</body>
</html>
