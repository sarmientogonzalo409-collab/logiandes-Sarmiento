# Actualizar el repositorio LogiAndes — Gonzalo Sarmiento

El repositorio ya fue creado y publicado. **No vuelvas a ejecutar `git init` ni `git remote add origin`.** Estas instrucciones sirven para incorporar los archivos corregidos sin perder la conexión Git existente.

## 1. Preparar los archivos
1. Descarga y extrae `LogiAndes_Tarea1_actualizado.zip`.
2. Abre la carpeta `LogiAndes_Tarea1_actualizado`.
3. Copia su contenido dentro de tu carpeta local del repositorio `logiandes-Sarmiento`.
4. Si Windows pregunta si deseas reemplazar archivos, acepta. No elimines la carpeta oculta `.git` de tu repositorio local.

## 2. Abrir Git Bash
Abre Git Bash dentro de la carpeta local `logiandes-Sarmiento`.

## 3. Comprobar y publicar los cambios
Ejecuta estos comandos uno por uno:

```bash
git status
git add .
git status
git commit -m "Corrige documentación y ADR de Tarea 1"
git push origin main
```

Si Git indica que no hay cambios para confirmar, revisa que hayas copiado los archivos dentro de la carpeta correcta del repositorio.

## 4. Verificar en GitHub
Abre https://github.com/sarmientogonzalo409-collab/logiandes-Sarmiento y confirma que:
- `README.md` muestra la URL real del repositorio.
- `informe/Sarmiento_Gonzalo_Tarea1.pdf` es la versión actualizada.
- `diagramas/` contiene los dos archivos `.mmd`.
- `adr/` contiene los tres ADR actualizados.

## 5. Entrega en el aula virtual
Carga `Sarmiento_Gonzalo_Tarea1.pdf`. El ZIP es un paquete auxiliar para actualizar el repositorio; no reemplaza el PDF solicitado por el aula virtual.
