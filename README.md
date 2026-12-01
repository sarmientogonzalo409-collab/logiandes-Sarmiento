# LogiAndes: propuesta de arquitectura de solución

## Información académica

| Campo | Descripción |
|---|---|
| Proyecto | LogiAndes |
| Estudiante | Gonzalo Sarmiento |
| Actividad | Tarea 1 – Diseño de arquitectura inicial y evaluación Well-Architected |
| Tipo de documento | Propuesta académica de arquitectura |

## 1. Descripción del proyecto

LogiAndes es un caso de estudio orientado al diseño de una solución tecnológica para apoyar los procesos de una empresa comercial y logística. La propuesta define una arquitectura inicial en la nube, considerando la disponibilidad de los servicios, la protección de la información, la continuidad operativa, la capacidad de evolución y la mantenibilidad de la solución.

## 2. Objetivo del repositorio

Centralizar los artefactos técnicos y académicos que sustentan la propuesta de arquitectura: informe principal, diagramas de arquitectura basados en C4 y registros de decisiones arquitectónicas (ADR).

## 3. Estructura del repositorio

```text
LogiAndes_Tarea1/
├── adr/
│   ├── ADR-001-estilo-arquitectonico.md
│   ├── ADR-002-recuperacion-desastres.md
│   └── ADR-003-modelo-despliegue.md
├── diagramas/
│   ├── contexto.mmd
│   └── contenedores.mmd
├── informe/
│   └── Sarmiento_Gonzalo_Tarea1.pdf
├── README.md
├── GUIA_GITHUB.md
└── .gitignore
```

## 4. Artefactos de arquitectura

- **Informe académico:** presenta el alcance, las características arquitectónicas, los indicadores SLI/SLO, objetivos de recuperación, evaluación Well-Architected, conclusiones y próximos pasos.
- **Modelo C4 – Contexto:** representa el sistema LogiAndes, sus actores y las relaciones con sistemas externos.
- **Modelo C4 – Contenedores:** describe los principales bloques de software, sus responsabilidades y relaciones.
- **ADR-001 – Estilo arquitectónico:** documenta la selección del estilo arquitectónico y sus compensaciones.
- **ADR-002 – Recuperación ante desastres:** registra las decisiones relacionadas con continuidad y recuperación.
- **ADR-003 – Modelo de despliegue:** describe el enfoque de despliegue propuesto y sus consideraciones.

Los diagramas se encuentran en formato Mermaid (`.mmd`) y pueden visualizarse directamente en GitHub o mediante [Mermaid Live Editor](https://mermaid.live/).

## 5. Consideraciones y supuestos

Este repositorio contiene un diseño de referencia con fines académicos; no representa una infraestructura desplegada ni evidencia de pruebas operativas. Los valores de SLI/SLO, RTO/RPO y disponibilidad son objetivos de diseño que deberán validarse mediante pruebas, monitoreo y datos reales de operación.

La selección de regiones de nube indicada en el informe constituye un supuesto técnico de la propuesta. Antes de procesar información personal real, deberán evaluarse los requisitos legales, regulatorios y de privacidad aplicables en Ecuador, incluidas las condiciones para transferencias internacionales de datos.

## 6. Repositorio y entrega

**Repositorio Git:** [LogiAndes – Gonzalo Sarmiento](https://github.com/sarmientogonzalo409-collab/logiandes-Sarmiento)

El informe final está disponible en `informe/Sarmiento_Gonzalo_Tarea1.pdf`. Para la entrega académica, debe cargarse ese documento en el aula virtual con el nombre `Sarmiento_Gonzalo_Tarea1.pdf`, de acuerdo con las indicaciones de la actividad.
