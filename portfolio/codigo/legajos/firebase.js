import { initializeApp } from "https://www.gstatic.com/firebasejs/10.12.0/firebase-app.js";
import { getFirestore } from "https://www.gstatic.com/firebasejs/10.12.0/firebase-firestore.js";
import { getStorage } from "https://www.gstatic.com/firebasejs/10.12.0/firebase-storage.js";

// For Firebase JS SDK v7.20.0 and later, measurementId is optional
const firebaseConfig = {
  apiKey: "AIzaSyC0_3b8FvqCZLQ38BoNh3v2p-Z_QZKRPS0",
  authDomain: "biblioteca-de-legajos.firebaseapp.com",
  databaseURL: "https://biblioteca-de-legajos-default-rtdb.firebaseio.com",
  projectId: "biblioteca-de-legajos",
  storageBucket: "biblioteca-de-legajos.firebasestorage.app",
  messagingSenderId: "858250634512",
  appId: "1:858250634512:web:bceef59bbafe857a5e7195",
  measurementId: "G-D49Q2K3DP9"
};

const app = initializeApp(firebaseConfig);
export const db = getFirestore(app);
export const storage = getStorage(app);
