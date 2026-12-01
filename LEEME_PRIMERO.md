# Publicar LogiAndes en GitHub — Gonzalo Sarmiento

## 1. Crear el repositorio
1. Entra en https://github.com/ e inicia sesión.
2. Pulsa **New repository**.
3. Nombre: `logiandes-sarmiento`.
4. Elige **Public** o **Private** según indique el docente.
5. No marques las opciones para crear README, `.gitignore` o licencia (ya están incluidos).
6. Pulsa **Create repository**.

Copia la URL HTTPS del repositorio, que tendrá esta forma:
`https://github.com/TU_USUARIO/logiandes-sarmiento.git`

## 2. Preparar la carpeta
1. Descarga y extrae `logiandes-sarmiento.zip`.
2. Guarda la carpeta extraída en una ubicación sencilla, por ejemplo `Documentos`.
3. Abre la carpeta `logiandes-sarmiento`.
4. Haz clic derecho en un espacio vacío y elige **Open Git Bash Here**.

## 3. Configurar Git (solo la primera vez en esa computadora)
Sustituye los datos por tu nombre y correo:
```bash
git config --global user.name "Gonzalo Sarmiento"
git config --global user.email "TU_CORREO_DE_GITHUB"
```
Comprueba la configuración:
```bash
git config --global --list
```

## 4. Subir los archivos
Ejecuta estos comandos uno por uno desde la carpeta raíz `logiandes-sarmiento`:
```bash
git init
git add .
git status
git commit -m "Entrega inicial - Tarea 1 LogiAndes"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/logiandes-sarmiento.git
git push -u origin main
```
**Importante:** reemplaza `TU_USUARIO` por tu usuario real de GitHub. No escribas literalmente el texto `TU_USUARIO`.

Si Git indica que `origin` ya existe, usa:
```bash
git remote set-url origin https://github.com/TU_USUARIO/logiandes-sarmiento.git
git push -u origin main
```

Si GitHub solicita autenticación, completa el inicio de sesión en el navegador que se abra. No compartas contraseñas ni tokens.

## 5. Verificar
1. Actualiza la página del repositorio en GitHub.
2. Confirma que aparecen `README.md`, `informe`, `diagramas` y `adr`.
3. Abre el PDF y comprueba la portada.
4. Copia la URL del repositorio para incluirla en el aula virtual.

## 6. Antes de entregar
- Reemplaza `TU_USUARIO` en la portada del PDF por tu usuario real.
- Si el repositorio es privado, concede al docente tutor acceso de lectura.
- Sube también el PDF al aula virtual si así lo exige la tarea.
- Revisa la Guía de laboratorio 1 del aula virtual y ajusta la evaluación Well-Architected si la plantilla institucional exige preguntas o evidencias específicas.
