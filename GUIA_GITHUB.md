# Guía de mantenimiento del repositorio en GitHub

Este documento reúne los procedimientos técnicos para actualizar y publicar cambios en el repositorio LogiAndes. No forma parte del contenido conceptual de la arquitectura; se incluye como referencia de administración del proyecto.

## 1. Requisitos previos

- Git instalado en el equipo.
- Acceso de escritura al repositorio: https://github.com/sarmientogonzalo409-collab/logiandes-Sarmiento
- Copia local del repositorio ya clonada y vinculada al remoto.

> **Importante:** si el repositorio local ya existe, no es necesario ejecutar `git init` ni configurar nuevamente `origin`.

## 2. Incorporar archivos actualizados

1. Descargue y extraiga el paquete de archivos del proyecto.
2. Abra la carpeta extraída y copie su contenido dentro de la carpeta local del repositorio `logiandes-Sarmiento`.
3. Si el sistema solicita confirmación para reemplazar archivos, acepte.
4. No elimine la carpeta oculta `.git`, ya que contiene el historial y la configuración del repositorio.

## 3. Registrar y publicar cambios

Abra Git Bash en la carpeta local del repositorio y ejecute los siguientes comandos, uno por uno:

```bash
git status
git add .
git status
git commit -m "Actualiza documentación del proyecto LogiAndes"
git push origin main
```

El primer `git status` permite revisar los cambios detectados. `git add .` prepara los archivos, `git commit` registra una versión en el historial local y `git push origin main` publica los cambios en la rama `main` del repositorio remoto.

Si Git informa que no hay cambios para confirmar, verifique que los archivos se hayan copiado en la carpeta correcta.

## 4. Verificación posterior

Acceda al repositorio y compruebe que los archivos actualizados estén visibles:

- `README.md`
- `informe/Sarmiento_Gonzalo_Tarea1.pdf`
- Los dos diagramas de la carpeta `diagramas/`.
- Los tres registros de decisión de la carpeta `adr/`.

## 5. Comandos útiles de consulta

```bash
git status                 # Estado de los archivos locales
git log --oneline -5       # Últimos cinco commits
git remote -v              # Repositorios remotos configurados
git pull origin main       # Obtener cambios remotos antes de trabajar
```

## 6. Entrega académica

El archivo solicitado para el aula virtual es `informe/Sarmiento_Gonzalo_Tarea1.pdf`. La guía y los demás archivos del repositorio son material complementario de documentación y mantenimiento.
