# Legajos Escolares

Aplicación web para gestión de legajos de alumnos y docentes.

---

## Configuración de Firebase

### 1. Crear proyecto en Firebase
1. Ir a https://console.firebase.google.com
2. Crear nuevo proyecto
3. Activar **Firestore Database** (modo producción o prueba)
4. Activar **Storage**

### 2. Registrar la app web
1. En Firebase Console → Configuración del proyecto → Agregar app (Web)
2. Copiar el objeto `firebaseConfig`
3. Pegarlo en `firebase.js` reemplazando los valores de ejemplo

### 3. Cargar los códigos de acceso en Firestore
En Firestore, crear manualmente:
- Colección: `config`
- Documento: `codigos`
- Campos:
  - `alumnos` → `"4455"`
  - `docentes` → `"5544"`

### 4. Reglas de Firestore (para pruebas)
```
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /{document=**} {
      allow read, write: if true;
    }
  }
}
```

### 5. Reglas de Storage (para pruebas)
```
rules_version = '2';
service firebase.storage {
  match /b/{bucket}/o {
    match /{allPaths=**} {
      allow read, write: if true;
    }
  }
}
```

---

## Estructura de archivos
```
legajos-escolar/
├── index.html      ← Login
├── alumnos.html    ← Tabla de alumnos
├── docentes.html   ← Tabla de docentes
├── legajo.html     ← Legajo individual (edición + imágenes)
├── firebase.js     ← Configuración Firebase
└── style.css       ← Estilos
```

## Cómo usar
1. Abrir `index.html` en el navegador (requiere servidor local o Firebase Hosting)
2. Ingresar nombre y código:
   - `4455` → accede a Alumnos
   - `5544` → accede a Docentes
3. Desde la tabla: buscar, agregar nuevos o hacer clic en **Ver todo**
4. En el legajo: editar datos, subir imágenes, descargar, imprimir o eliminar

## Servidor local rápido (con Node.js)
```
npx serve .
```
O con Python:
```
python -m http.server 8080
```
