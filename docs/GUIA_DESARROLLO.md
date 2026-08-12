# Guía de referencia: commits, versionado y releases

Notas personales sobre cómo organizar el ciclo de desarrollo del proyecto.
Proyecto de un solo desarrollador, así que se prioriza lo que aporta orden y se
descarta el proceso que solo existe para coordinar equipos.

---

## 1. Conventional Commits

### Qué es

Una convención de formato para los mensajes de commit. En lugar de escribir
mensajes libres tipo "arreglado bug" o "cambios varios", se sigue una estructura
fija:

```
<tipo>(<alcance opcional>): <descripción corta>

<cuerpo opcional con más detalle>

<footer opcional>
```

### Tipos más comunes

| Tipo | Cuándo usarlo |
|------|---------------|
| `feat:` | Añades una funcionalidad nueva |
| `fix:` | Arreglas un bug |
| `docs:` | Cambios solo en documentación |
| `chore:` | Mantenimiento (dependencias, configuración) sin afectar al código de la app |
| `refactor:` | Reestructuras código sin cambiar su comportamiento |
| `test:` | Añades o modificas tests |
| `style:` | Cambios de formato (espacios, indentación) sin afectar lógica |

### Ejemplos

```
feat: add user authentication with JWT
fix: correct off-by-one error in pagination
docs: update installation instructions in README
chore: bump pytest to 8.2.0
refactor: extract database connection logic into separate module
```

Si el cambio rompe compatibilidad con versiones anteriores (breaking change), se
marca con `!`:

```
feat!: change API response format from XML to JSON
```

También se puede indicar escribiendo `BREAKING CHANGE:` en el cuerpo del commit.

### Por qué merece la pena

Como el mensaje sigue un formato predecible, hay herramientas
(`semantic-release`, `standard-version`, `git-cliff`) que leen todos los commits
desde el último tag y **generan el changelog automáticamente**:

```markdown
## v0.3.0

### Features
- add user authentication with JWT
- add password reset flow

### Bug Fixes
- correct off-by-one error in pagination

### Breaking Changes
- change API response format from XML to JSON
```

Sin esta convención habría que escribir el changelog a mano releyendo un
historial lleno de mensajes tipo "fix", "arreglo", "wip".

Además, esas herramientas pueden decidir automáticamente el siguiente número de
versión siguiendo Semantic Versioning (ver sección 2).

### Coste de adoptarlo

Mínimo. Solo hay que acostumbrarse a anteponer el tipo. Extensiones de VSCode
ofrecen un desplegable con los tipos para no memorizarlos. `commitlint` puede
validar el formato antes de aceptar el commit, pero para un proyecto en solitario
probablemente basta con el hábito manual al principio.

---

## 2. Versionado semántico (SemVer)

Formato `MAJOR.MINOR.PATCH`, por ejemplo `1.4.2`.

| Parte | Se sube cuando |
|-------|----------------|
| **PATCH** | Solo hubo `fix:` (`0.1.0` → `0.1.1`) |
| **MINOR** | Hubo algún `feat:` (`0.1.0` → `0.2.0`) |
| **MAJOR** | Hubo un breaking change (`0.1.0` → `1.0.0`) |

**Matiz importante:** mientras estás en `0.x`, el proyecto se considera
inestable, así que un breaking change normalmente sube el MINOR en vez del MAJOR.
El salto a `1.0.0` se reserva para cuando declaras la API estable.

---

## 3. Ciclo de vida de un release

### Paso a paso

**1. Trabajas normalmente sin tocar versiones.**

Durante el desarrollo día a día solo haces commits con Conventional Commits. La
versión no cambia en cada commit, solo cuando decides que hay un punto de
entrega.

**2. Decides que un conjunto de cambios forma una versión.**

Suele coincidir con cerrar un milestone, o simplemente con que ya hay algo
estable que quieres marcar como checkpoint. No hay regla fija de "cada X commits"
o "cada semana".

**3. Determinas el nuevo número según SemVer** (ver tabla arriba).

**4. Creas el tag en git.**

```bash
git tag -a v0.2.0 -m "Release v0.2.0"
git push origin v0.2.0
```

**5. Publicas la GitHub Release.**

En GitHub: **Releases → Draft a new release →** seleccionas el tag → pegas o
generas el changelog → publicas. GitHub tiene un botón "Generate release notes"
que agrupa los PRs mergeados, aunque con Conventional Commits y una herramienta
dedicada el resultado sale más limpio (agrupado por tipo, no por PR).

### Cómo encaja con milestones

```
Milestone "v0.1 - MVP" (issues #1-#15)
  → cierras todos los issues
  → tag v0.1.0
  → GitHub Release "v0.1.0"

Milestone "v0.2 - Auth" (issues #16-#25)
  → cierras issues
  → tag v0.2.0
  → GitHub Release "v0.2.0"
```

No tienen que coincidir exactamente (a veces sacas un `v0.1.1` solo por un fix
urgente), pero como estructura mental funciona bien.

### Cuándo NO hace falta versionar

Al principio absoluto, mientras todo es experimental y cambia cada día, no tiene
sentido taguear constantemente. Es razonable esperar a tener el primer MVP
mínimamente usable antes del primer `v0.1.0`. Antes de eso, trabajas en `main`
sin tags.

### Valor real en un proyecto en solitario

- Puntos de referencia en el tiempo ("funcionaba en v0.3, se rompió en v0.4")
- Poder volver atrás con `git checkout v0.3.0`
- Tener el hábito hecho si algún momento publicas el proyecto

---

## 4. Automatización con GitHub Actions

### Archivos necesarios

```
tu-repo/
├── .github/
│   └── workflows/
│       └── release.yml
├── .releaserc.json
└── VERSION
```

### `.github/workflows/release.yml`

```yaml
name: Release

on:
  push:
    branches:
      - main

permissions:
  contents: write
  issues: write
  pull-requests: write

jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4
        with:
          fetch-depth: 0
          persist-credentials: false

      - name: Set up Node.js
        uses: actions/setup-node@v4
        with:
          node-version: 20

      - name: Install semantic-release and plugins
        run: npm install --no-save semantic-release @semantic-release/changelog @semantic-release/git @semantic-release/exec

      - name: Run semantic-release
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: npx semantic-release
```

Nota: `fetch-depth: 0` es imprescindible, porque `semantic-release` necesita todo
el historial de commits y tags para saber desde dónde calcular la versión.

### `.releaserc.json`

```json
{
  "branches": ["main"],
  "plugins": [
    ["@semantic-release/commit-analyzer", { "preset": "conventionalcommits" }],
    ["@semantic-release/release-notes-generator", { "preset": "conventionalcommits" }],
    ["@semantic-release/changelog", { "changelogFile": "CHANGELOG.md" }],
    ["@semantic-release/exec", { "prepareCmd": "echo ${nextRelease.version} > VERSION" }],
    ["@semantic-release/git", {
      "assets": ["CHANGELOG.md", "VERSION"],
      "message": "chore(release): ${nextRelease.version} [skip ci]\n\n${nextRelease.notes}"
    }],
    "@semantic-release/github"
  ]
}
```

### Qué hace el flujo

1. Haces push o merge a `main`.
2. El workflow arranca e instala `semantic-release`.
3. Lee todos los commits desde el último tag y aplica las reglas de SemVer:
   - Solo `fix:` → PATCH
   - Algún `feat:` → MINOR
   - Algún `feat!:` o `BREAKING CHANGE:` → MAJOR
   - Nada relevante (solo `docs:`, `chore:`) → **no crea release**, termina sin
     hacer nada
4. Si toca release, automáticamente:
   - Actualiza `CHANGELOG.md`
   - Escribe la nueva versión en `VERSION`
   - Commitea esos archivos con `chore(release): X.Y.Z [skip ci]`
     (el `[skip ci]` evita que ese commit vuelva a disparar el workflow)
   - Crea el tag `vX.Y.Z`
   - Publica la GitHub Release con el changelog como descripción

### Setup en el repo (una sola vez)

1. Copiar los tres archivos a sus rutas.
2. **Settings → Actions → General → Workflow permissions** → activar
   "Read and write permissions". Sin esto el workflow no puede hacer push del
   changelog ni crear releases.
3. Empezar a commitear con Conventional Commits y hacer push a `main`.
4. El primer push con un `feat:` o `fix:` dispara el primer release.

### Variante para reflejar la versión en `pyproject.toml`

Si quieres que `pip` reporte correctamente la versión del paquete, modifica
`prepareCmd`:

```json
"prepareCmd": "echo ${nextRelease.version} > VERSION && sed -i 's/^version = .*/version = \"${nextRelease.version}\"/' pyproject.toml"
```

Y añade `"pyproject.toml"` a la lista `assets` del plugin
`@semantic-release/git`.

---

## 5. Configuración de plantillas de issues

### Ubicación

```
.github/
└── ISSUE_TEMPLATE/
    ├── bug_report.md
    ├── feature_request.md
    ├── chore.md
    └── config.yml
```

GitHub detecta esta carpeta automáticamente. Al pulsar "New issue" aparece un
selector con las plantillas disponibles.

### Qué es `config.yml`

No es una plantilla, es el archivo que **configura el comportamiento del
selector**.

```yaml
blank_issues_enabled: true
contact_links:
  - name: Pregunta o discusión general
    url: https://github.com/OWNER/REPO/discussions
    about: Para dudas o ideas que no son ni un bug ni una feature concreta todavía
```

**`blank_issues_enabled`**

Controla si se permite crear un issue en blanco, sin plantilla.

- `true`: aparece la opción "Open a blank issue" junto a tus plantillas. Cómodo
  para apuntar algo rápido sin rellenar formularios.
- `false`: fuerza a usar siempre una plantilla. Útil si en el futuro colaboras
  con más gente y quieres consistencia.

**`contact_links`**

Lista de enlaces externos que aparecen en el selector pero que, en vez de abrir
un issue, redirigen a otro sitio. Cada entrada tiene:

- `name`: texto mostrado en el selector
- `url`: destino del enlace
- `about`: descripción corta debajo del nombre

El ejemplo apunta a GitHub Discussions, una función separada (pestaña
"Discussions") para conversaciones abiertas y brainstorming, cosas que no son
tareas accionables.

**Importante:** Discussions no viene activado por defecto. Hay que habilitarlo en
**Settings → General → Features → Discussions**. Si no vas a usarlo, borra el
bloque `contact_links` y deja solo:

```yaml
blank_issues_enabled: true
```

### Separación conceptual

- **Issues** = trabajo concreto y accionable que quieres cerrar en algún momento
- **Discussions** = ideas sueltas, dudas, notas que no son tareas todavía

---

## 6. Checklist rápido de arranque

- [ ] Crear `ROADMAP.md` en la raíz con visión, fases y fuera de alcance
- [ ] Crear `.github/ISSUE_TEMPLATE/` con las plantillas y `config.yml`
- [ ] Definir labels básicos (`bug`, `feature`, `chore`, `refactor`, `docs`, prioridades)
- [ ] Crear el primer milestone ("v0.1 - MVP")
- [ ] Añadir CI mínimo (lint + tests en cada push)
- [ ] Copiar `release.yml`, `.releaserc.json` y `VERSION`
- [ ] Activar "Read and write permissions" en Settings → Actions
- [ ] Empezar a commitear con Conventional Commits desde el primer día

---

## Referencias

- Conventional Commits: https://www.conventionalcommits.org/
- Semantic Versioning: https://semver.org/
- semantic-release: https://semantic-release.gitbook.io/
