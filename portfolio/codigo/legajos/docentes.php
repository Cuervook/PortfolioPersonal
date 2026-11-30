<?php /* docentes.php */ ?>
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Docentes — Legajos</title>
  <link rel="stylesheet" href="docentes.css">
</head>
<body>

<nav>
  <h1>📁 Legajos — Docentes</h1>
  <span id="nav-user"></span>
  <button onclick="salir()">Salir</button>
</nav>

<div class="container">
  <div class="top-bar">
    <h2>Listado de Docentes</h2>
    <div class="search-box">
      <select id="criterio">
        <option value="nombre">Nombre</option>
        <option value="apellido">Apellido</option>
        <option value="dni">DNI</option>
        <option value="fechaNac">Fecha de Nacimiento</option>
      </select>
      <input type="text" id="buscar" placeholder="Buscar..." oninput="filtrar()" />
    </div>
    <button class="btn-add" onclick="abrirModal()">+ Nuevo Docente</button>
  </div>

  <div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>Apellido</th>
          <th>Nombre</th>
          <th>DNI</th>
          <th>Fecha Nac.</th>
          <th>Materia</th>
          <th>Acción</th>
        </tr>
      </thead>
      <tbody id="tabla-body">
        <tr><td colspan="6" style="text-align:center;padding:20px;color:#888">Cargando...</td></tr>
      </tbody>
    </table>
  </div>
</div>

<!-- Modal nuevo docente -->
<div class="modal-overlay" id="modal">
  <div class="modal">
    <h3>Nuevo Docente</h3>
    <div class="campo"><label>Apellido</label><input id="m-apellido" /></div>
    <div class="campo"><label>Nombre</label><input id="m-nombre" /></div>
    <div class="campo"><label>DNI</label><input id="m-dni" /></div>
    <div class="campo"><label>Fecha de Nacimiento</label><input type="date" id="m-fechaNac" /></div>
    <div class="campo"><label>Materia / Área</label><input id="m-materia" placeholder="ej: Matemática" /></div>
    <div class="modal-actions">
      <button class="btn-save" onclick="guardarNuevo()">Guardar</button>
      <button class="btn-back" onclick="cerrarModal()">Cancelar</button>
    </div>
  </div>
</div>

<div class="toast" id="toast"></div>

<script type="module">
  import { db } from './firebase.js';
  import {
    collection, getDocs, addDoc, query, orderBy
  } from "https://www.gstatic.com/firebasejs/10.12.0/firebase-firestore.js";

  if (!sessionStorage.getItem('secretaria') || sessionStorage.getItem('seccion') !== 'docentes') {
    window.location.href = 'index.php';
  }
  document.getElementById('nav-user').textContent = sessionStorage.getItem('secretaria');

  let todos = [];

  async function cargar() {
    const q = query(collection(db, 'docentes'), orderBy('apellido'));
    const snap = await getDocs(q);
    todos = snap.docs.map(d => ({ id: d.id, ...d.data() }));
    renderTabla(todos);
  }

  function renderTabla(lista) {
    const tbody = document.getElementById('tabla-body');
    if (!lista.length) {
      tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;padding:20px;color:#888">Sin resultados</td></tr>';
      return;
    }
    tbody.innerHTML = lista.map(d => `
      <tr>
        <td>${d.apellido || ''}</td>
        <td>${d.nombre || ''}</td>
        <td>${d.dni || ''}</td>
        <td>${d.fechaNac || ''}</td>
        <td>${d.materia || ''}</td>
        <td><button class="btn-ver" onclick="verLegajo('${d.id}')">Ver todo</button></td>
      </tr>
    `).join('');
  }

  window.filtrar = function () {
    const criterio = document.getElementById('criterio').value;
    const texto = document.getElementById('buscar').value.toLowerCase();
    const filtrados = todos.filter(d => (d[criterio] || '').toLowerCase().includes(texto));
    renderTabla(filtrados);
  };

  window.verLegajo = function (id) {
    window.location.href = `legajo.php?tipo=docentes&id=${id}`;
  };

  window.abrirModal  = () => document.getElementById('modal').classList.add('active');
  window.cerrarModal = () => document.getElementById('modal').classList.remove('active');

  window.guardarNuevo = async function () {
    const datos = {
      apellido: document.getElementById('m-apellido').value.trim(),
      nombre:   document.getElementById('m-nombre').value.trim(),
      dni:      document.getElementById('m-dni').value.trim(),
      fechaNac: document.getElementById('m-fechaNac').value,
      materia:  document.getElementById('m-materia').value.trim(),
    };
    if (!datos.apellido || !datos.nombre) { mostrarToast('Apellido y nombre son obligatorios.', true); return; }
    await addDoc(collection(db, 'docentes'), datos);
    cerrarModal();
    mostrarToast('Docente agregado.');
    cargar();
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
