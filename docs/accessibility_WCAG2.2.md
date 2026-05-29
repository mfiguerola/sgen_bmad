---
# Configuración global de accesibilidad para agentes de IA
target_conformity: AA       # Nivel base. Los agentes deben usar este parámetro para validar los entregables. Si una regla especifica nivel "AAA", el agente debe aplicarla solo si se activa un flag o tratarla como recomendación estricta.
strict_mode: true           # Si es true, el agente debe fallar la validación si se detecta alguna violación de las reglas aplicables.
---

# Manual de Arquitectura e Implementación: Reglas de Accesibilidad (WCAG 2.2)
**Dirigido al Agente: Product Owner/Manager `[PO/PM]`, Diseñador `[UX/UI]` y Desarrollador Front-End `[Dev]`**

Este documento maestro define los criterios de conformidad de la WCAG 2.2 del W3C de forma operativa para que los agentes de IA puedan consumirlos e implementarlos de manera autónoma en el proceso de desarrollo de software.

---

## 1. Arquitectura Base y Robustez del Código (Principio Robusto)

*   **Regla 1.1: [Dev] Semántica y Roles (Criterio [4.1.2 - A](https://www.w3.org/WAI/WCAG22/Understanding/name-role-value.html)).** Todos los componentes interactivos de la interfaz deben poseer un rol explícito (nativo o ARIA) y un nombre accesible (`aria-label`, `aria-labelledby` o texto descriptivo). Los estados configurables (ej. activo, expandido) deben ser determinados programáticamente.
    *   *Ejemplo de Código:*
        ```html
        <!-- Correct: Semantic button with state representation -->
        <button id="nav-toggle" aria-expanded="false" aria-controls="nav-menu">
          Open Menu
        </button>

        <!-- Incorrect: Non-semantic div used as button without role or states -->
        <div id="nav-toggle-bad" onclick="toggleMenu()">
          Open Menu
        </div>
        ```
*   **Regla 1.2: [Dev] Mensajes de Estado (Criterio [4.1.3 - AA](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html)).** En contenidos con actualizaciones dinámicas asíncronas, los mensajes de estado deben anunciarse a tecnologías de asistencia sin necesidad de recibir el foco del teclado utilizando regiones activas (`aria-live="polite"` o `role="status"`).
    *   *Ejemplo de Código:*
        ```html
        <!-- Correct: Announcement of dynamic changes without shifting focus -->
        <div role="status" aria-live="polite" id="toast-notification">
          Settings updated successfully.
        </div>
        ```
*   **Regla 1.3: [Dev] Marcado Estructurado y Válido (Restricción técnica obligatoria) (Criterio [4.1.1 - A (Obsoleto en WCAG 2.2)](https://www.w3.org/WAI/WCAG22/Understanding/parsing.html)).** Aunque eliminado formalmente de la WCAG 2.2 debido al soporte avanzado de los navegadores, el agente DEBE garantizar la validez del marcado HTML con etiquetas de apertura/cierre válidas y sin IDs duplicados.

---

## 2. Construcción de Interfaz, Visualización y Diseño (Principio Perceptible)

### Contraste y Color
*   **Regla 2.1: [PO/PM] [UX/UI] Uso del Color (Criterio [1.4.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html)).** El color no debe emplearse como el único medio visual para transmitir información, indicar acciones, solicitar respuestas o distinguir elementos. Debe acompañarse de texto, formas, patrones o iconos con nombres accesibles.
    *   *Ejemplo de Código:*
        ```html
        <!-- Correct: Error shown with color AND an icon with text alternative -->
        <div class="error-message">
          <span class="icon-error" aria-hidden="true">⚠️</span>
          <span>Error: Please enter a valid email address.</span>
        </div>
        ```
*   **Regla 2.2: [UX/UI] Contraste de Texto (Criterios [1.4.3 - AA](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) y [1.4.6 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/contrast-enhanced.html)).** El texto regular debe tener un contraste mínimo de **4.5:1** (Nivel AA) o **7:1** (Nivel AAA) contra su fondo. Para texto grande (mínimo 18pt/24px o 14pt/18.66px en negrita), el contraste debe ser de **3:1** (AA) o **4.5:1** (AAA).
    *   *Heurística para el Agente:* Utilizar utilidades de software (como `color-contrast` en tests de accesibilidad) para validar el ratio en cada componente diseñado o implementado.
*   **Regla 2.3: [UX/UI] Contraste No Textual (Criterio [1.4.11 - AA](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)).** Los componentes activos de la interfaz (incluyendo sus estados enfocado, activo o deshabilitado si son operables) y los objetos gráficos significativos deben mantener un contraste mínimo de **3:1** respecto a los colores circundantes.

### Apariencia del Foco (Novedades WCAG 2.2)
*   **Regla 2.4: [UX/UI] [Dev] Foco Visible y Apariencia (Criterios [2.4.7 - AA](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html) y [2.4.13 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/focus-appearance-enhanced.html)).** Cualquier elemento interactivo operable por teclado debe poseer un indicador de foco visible claro. Para el nivel AAA, el área del indicador de foco debe medir al menos el perímetro exterior del componente de **2 píxeles CSS** de grosor y mantener un contraste mínimo de **3:1** entre su estado enfocado y desenfocado.
    *   *Ejemplo de Código:*
        ```css
        /* Correct: Custom high-visibility focus outline */
        button:focus-visible {
          outline: 2px solid #005a9c;
          outline-offset: 2px;
        }
        ```
*   **Regla 2.5: [UX/UI] [Dev] Foco No Oculto (Criterios [2.4.11 - AA](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html) y [2.4.12 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-enhanced.html)).** Al recibir el foco por teclado, el elemento interactivo **no debe quedar completamente tapado** por componentes flotantes o fijos creados por el autor (como banners adhesivos o modales) en Nivel AA. En Nivel AAA, **ninguna parte** del elemento enfocado puede verse obstruida por dichos componentes.
  * *Heurística para el Agente:* Para asegurar esto de forma programática, el agente debe aplicar márgenes de desplazamiento en CSS en los contenedores interactivos para que, al tabular, el foco NUNCA quede escondido debajo de un elemento con posicionamiento fijo o persistente.

### Adaptabilidad y Visualización
*   **Regla 2.6: [UX/UI] [Dev] Reflow / Responsive (Criterio [1.4.10 - AA](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html)).** Todo el contenido debe renderizarse sin requerir scroll horizontal en resoluciones equivalentes a un ancho de **320 píxeles CSS**, ni scroll vertical en un alto equivalente a **256 píxeles CSS**. Esto permite hacer zoom del 400% en un navegador de escritorio (1280px).
*   **Regla 2.7: [UX/UI] [Dev] Adaptación del Texto (Criterios [1.4.4 - AA](https://www.w3.org/WAI/WCAG22/Understanding/resize-text.html) y [1.4.12 - AA](https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html)).** El texto debe poder escalarse hasta un **200%** sin romper el diseño. El sistema debe tolerar la personalización de estilos de usuario: interlineado a 1.5, espaciado de párrafos a 2 veces la fuente, espaciado de letras a 0.12 veces la fuente y espaciado de palabras a 0.16 veces la fuente sin que los textos se trunquen o solapen.
    *   *Heurística para el Agente:* Queda prohibido usar anchos (`width`) ni altos (`height`) fijos en píxeles (px) para contenedores que alberguen texto, así como usar valores absolutos. Utilizar unidades relativas como `rem`, `em`, `min-content` o `max-content`para permitir la expansión del texto.
*   **Regla 2.8: [PO/PM] [UX/UI] Presentación Visual Avanzada (Criterio [1.4.8 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/visual-presentation.html)).** Se deben ofrecer mecanismos para seleccionar colores de fondo y texto personalizados, no usar texto justificado en ambos márgenes y no superar los 80 caracteres de ancho de línea.
*   **Regla 2.9: [UX/UI] [Dev] Imágenes de Texto (Criterios [1.4.5 - AA](https://www.w3.org/WAI/WCAG22/Understanding/images-of-text.html) y [1.4.9 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/images-of-text-no-exception.html)).** El texto de la interfaz debe ser real y no formar parte de una imagen (mapas de bits), excepto para logos corporativos o si la tipografía es estrictamente esencial.
*   **Regla 2.10: [UX/UI] [Dev] Orientación de Pantalla (Criterio [1.3.4 - AA](https://www.w3.org/WAI/WCAG22/Understanding/orientation.html)).** El contenido y funcionamiento de la aplicación deben adaptarse a las orientaciones horizontal y vertical de forma fluida, a menos que una orientación específica sea estrictamente esencial. 
  * *Heurística para el agente:* La complejidad técnica de una interfaz NO justifica bloquear la orientación de la pantalla. Esta excepción SOLO es válida si el cambio de orientación rompe la naturaleza o propósito del componente (ejemplo: un piano virtual).

---

## 3. Navegación, Enlaces y Orientación

*   **Regla 3.1: [UX/UI] [Dev] Salto de Bloques y Título (Criterios [2.4.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/bypass-blocks.html) y [2.4.2 - A](https://www.w3.org/WAI/WCAG22/Understanding/page-titled.html)).** Debe existir un mecanismo (ej. un enlace skip-link) para saltar bloques de navegación repetidos. Cada página o pantalla del sistema debe poseer un título descriptivo y único (`<title>` en HTML o encabezado principal único).
    *   *Ejemplo de Código:*
        ```html
        <!-- Correct: Skip link at the very top of the DOM -->
        <a href="#main-content" class="skip-link">Skip to main content</a>
        <main id="main-content">
          <h1>Dashboard Overview</h1>
        </main>
        ```
*   **Regla 3.2: [PO/PM] Propósito de los Enlaces (Criterios [2.4.4 - A](https://www.w3.org/WAI/WCAG22/Understanding/link-purpose-in-context.html) y [2.4.9 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/link-purpose-link-only.html)).** El texto de un enlace debe dejar claro su destino o propósito. En Nivel A se permite que se entienda en base al contexto del párrafo/lista adyacente. En Nivel AAA, el texto del enlace **debe explicarse por sí mismo** de forma aislada. 
  * *Heurística para el agente:* Queda estrictamente prohibido generar enlaces con textos genéricos descontextualizados como "Haga clic aquí", "Más info" o "Leer más". El texto debe describir la acción o el destino concreto. 
*   **Regla 3.3: [PO/PM] [UX/UI] Vías de Navegación y Ubicación (Criterios [2.4.5 - AA](https://www.w3.org/WAI/WCAG22/Understanding/multiple-ways.html) y [2.4.8 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/location.html)).** Proveer al menos dos métodos para localizar cualquier página del sitio (ej. buscador interno, menú principal, mapa del sitio). Además, se debe indicar de forma clara la ubicación del usuario en el sitio actual (ej. mediante breadcrumbs o migas de pan).
*   **Regla 3.4: [PO/PM] [UX/UI] Consistencia en Ayuda y Navegación (Criterios [3.2.3 - AA](https://www.w3.org/WAI/WCAG22/Understanding/consistent-navigation.html) y [3.2.6 - A](https://www.w3.org/WAI/WCAG22/Understanding/consistent-help.html)).** Los elementos de navegación y los mecanismos de ayuda repetidos (como soporte, contacto, FAQs) que aparezcan en múltiples páginas de un sitio web o aplicación deben presentarse en el **mismo orden relativo** en cada página.

---

## 4. Teclado, Punteros y Gestos Táctiles (Principio Operable)

### Operabilidad por Teclado
*   **Regla 4.1: [Dev] Acceso por Teclado y Trampas de Foco (Criterios [2.1.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/keyboard.html), [2.1.2 - A](https://www.w3.org/WAI/WCAG22/Understanding/no-keyboard-trap.html) y [2.1.3 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/keyboard-no-exception.html)).** Toda la funcionalidad de la aplicación debe poder operarse únicamente mediante teclado sin requerir tiempos de pulsación específicos. Si un componente (ej. un modal) captura el foco, debe existir un método claro e inequívoco para devolverlo a la página base (evitando trampas de foco).
*   **Regla 4.2: [Dev] Orden de Foco Secuencial (Criterio [2.4.3 - A](https://www.w3.org/WAI/WCAG22/Understanding/focus-order.html)).** Al navegar por tabulación, el foco debe seguir un orden lógico y coherente que preserve la legibilidad, el significado y la operabilidad de la interfaz de usuario.
*   **Regla 4.3: [Dev] Atajos de Teclado (Criterio [2.1.4 - A](https://www.w3.org/WAI/WCAG22/Understanding/character-key-shortcuts.html)).** Si la interfaz de usuario define atajos usando una sola tecla (ej. presionar "m" para abrir correo), el sistema debe permitir al usuario apagar el atajo, reasignarlo para incluir modificadores (`Ctrl`, `Alt`, `Cmd`) o asegurar que solo funcione cuando el componente específico tenga el foco.

### Punteros y Áreas de Interacción
*   **Regla 4.4: [UX/UI] Tamaño del Área de Interacción (Criterios [2.5.8 - AA](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html) y [2.5.5 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced.html)).** Los elementos táctiles o interactivos deben tener un tamaño de área activa de al menos **24x24 píxeles CSS** (Nivel AA) o **44x44 píxeles CSS** (Nivel AAA), o incorporar espacio en blanco alrededor para evitar colisiones.
    *   *Excepciones:* Elementos interactivos dentro de un flujo de texto regular o que utilicen componentes nativos del navegador no modificados.
*   **Regla 4.5: [Dev] Cancelación del Evento de Puntero (Criterio [2.5.2 - A](https://www.w3.org/WAI/WCAG22/Understanding/pointer-cancellation.html)).** Para evitar pulsaciones accidentales, las acciones interactivas no deben dispararse al presionar el ratón o pantalla (`mousedown`, `pointerdown`). Deben ejecutarse en el evento de soltar (`click`, `mouseup`, `pointerup`), con opción de cancelar la acción si se arrastra el puntero fuera de la zona interactiva.
*   **Regla 4.6: [UX/UI] [Dev] Alternativas para Gestos de Arrastre (Criterios [2.5.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/pointer-gestures.html) y [2.5.7 - AA](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html)).** Toda funcionalidad basada en gestos multipunto o trayectorias (ej. zoom táctil, sliders) debe ofrecer una alternativa operable mediante un único toque directo o clic. Las acciones de arrastrar (*dragging*, como kanbans o sliders de rango) deben ofrecer alternativas mediante clics simples o pulsaciones de teclado (ej. botones de dirección).
*   **Regla 4.7: [PO/PM] [Dev] Actuación por Movimiento (Criterio [2.5.4 - A](https://www.w3.org/WAI/WCAG22/Understanding/motion-actuation.html)).** Si el sistema ofrece funcionalidad activada por el movimiento físico del dispositivo (ej. agitar para borrar), se debe proporcionar una alternativa mediante controles convencionales en pantalla, y permitir la desactivación total del sensor.
*   **Regla 4.8: [Dev] Etiqueta en Nombre Accesible (Criterio [2.5.3 - A](https://www.w3.org/WAI/WCAG22/Understanding/label-in-name.html)).** Para componentes interactivos que contengan texto visible (ej. un botón con la etiqueta "Aceptar"), el atributo de nombre accesible programático (`aria-label` o `aria-labelledby`) debe contener textualmente el texto visible.
    *   *Ejemplo de Código:*
        ```html
        <!-- Correct: Accessible name starts with visible label text -->
        <button aria-label="Delete shopping cart item 142">Delete</button>

        <!-- Incorrect: Accessible name does not match or contain visible text -->
        <button aria-label="Remove item">Delete</button>
        ```
*   **Regla 4.9: [Dev] Mecanismos Concurrentes (Criterio [2.5.6 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/concurrent-input-mechanisms.html)).** No se debe restringir el uso simultáneo de múltiples dispositivos de entrada. El usuario debe poder alternar libremente entre ratón, pantalla táctil, voz y teclado en cualquier fase de su flujo de trabajo.

---

## 5. Entrada de Datos, Errores y Autenticación (Principio Comprensible)

*   **Regla 5.1: [Dev] Autocompletado y Propósito de Entrada (Criterios [1.3.5 - AA](https://www.w3.org/WAI/WCAG22/Understanding/identify-input-purpose.html) y [1.3.6 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/identify-purpose.html)).** Todos los campos de entrada que recopilen datos personales comunes del usuario deben especificar programáticamente su propósito a través del estándar `autocomplete` (ej. `autocomplete="email"`).
    *   *Ejemplo de Código:*
        ```html
        <!-- Correct: Explicit autocomplete attribute -->
        <label for="user-email">Email Address</label>
        <input type="email" id="user-email" autocomplete="email" required>
        ```
*   **Regla 5.2: [PO/PM] [Dev] Gestión de Errores e Indicaciones (Criterios [3.3.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/error-identification.html), [3.3.3 - AA](https://www.w3.org/WAI/WCAG22/Understanding/error-suggestion.html) y [3.3.5 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/help.html)).** Si el sistema detecta un error de entrada, el elemento incorrecto debe identificarse inequívocamente y describirse mediante texto accesible (por ejemplo, enlazando el error al input con `aria-describedby`). El sistema debe ofrecer sugerencias claras de corrección automáticas y ayuda contextual en Nivel AAA.
    *   *Ejemplo de Código:*
        ```html
        <!-- Correct: Error text associated using aria-describedby -->
        <label for="user-phone">Phone Number</label>
        <input type="tel" id="user-phone" aria-describedby="phone-error-msg" aria-invalid="true">
        <span id="phone-error-msg" class="error-text">Error: Use the format +34XXXXXXXXX.</span>
        ```
*   **Regla 5.3: [PO/PM] Prevención de Errores Críticos (Criterios [3.3.4 - AA](https://www.w3.org/WAI/WCAG22/Understanding/error-prevention-legal-financial-data-reversing.html) y [3.3.6 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/error-prevention-all.html)).** Para transacciones financieras, trámites legales o eliminación irreversible de datos, la acción debe poder deshacerse, confirmarse mediante un paso explícito de revisión previa o someterse a validación estricta antes de ejecutarse.
*   **Regla 5.4: [PO/PM] [UX/UI] Instrucciones y Etiquetas (Criterio [3.3.2 - A](https://www.w3.org/WAI/WCAG22/Understanding/labels-or-instructions.html)).** Proporcionar etiquetas descriptivas claras o textos de instrucción en pantalla asociados formalmente a los campos de entrada de datos. 
  *   *Heurística para el agente:* Queda estrictamente prohibido depender exclusivamente de textos tipo placeholder único mecanismo de etiquetado o sustituto de la etiqueta visible.
*   **Regla 5.5: [PO/PM] [Dev] Entrada de Datos Redundante (Criterio [3.3.7 - AA](https://www.w3.org/WAI/WCAG22/Understanding/redundant-entry.html)).** En procesos que requieran múltiples pasos o inputs idénticos de datos ya proporcionados en el mismo flujo (ej. dirección de envío y facturación), el sistema debe autocompletar o permitir la selección de la información previamente introducida.
*   **Regla 5.6: [PO/PM] [Dev] Autenticación Accesible (Criterios [3.3.8 - AA](https://www.w3.org/WAI/WCAG22/Understanding/accessible-authentication-minimum.html) y [3.3.9 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/accessible-authentication-enhanced.html)).** El proceso de autenticación de usuarios **no debe basarse de forma exclusiva en pruebas cognitivas** (como resolver puzles, realizar cálculos, reescribir caracteres distorsionados o memorizar contraseñas complejas). Debe existir soporte nativo para gestores de contraseñas, permitir copiar y pegar datos o proveer mecanismos alternativos como inicio de sesión OAuth, PIN temporal o reconocimiento biométrico. En nivel AAA, no se permite requerir reconocimiento visual de objetos o imágenes de usuario de forma exclusiva.

---

## 6. Lógica Dinámica, Interrupciones y Tiempo (Comportamiento)

*   **Regla 6.1: [PO/PM] [Dev] Control de Límites de Tiempo (Criterios [2.2.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/timing-adjustable.html), [2.2.3 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/no-timing.html) y [2.2.6 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/timeouts.html)).** Cualquier límite temporal (ej. expiración de sesión) debe poder pausarse, desactivarse o extenderse por el usuario de forma simple. Debe notificarse al usuario con al menos 20 segundos de antelación y permitir su renovación mediante una sola acción del teclado (ej. barra espaciadora o clic).
*   **Regla 6.2: [UX/UI] [Dev] Elementos con Movimiento Automático (Criterio [2.2.2 - A](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html)).** Todo elemento que parpadee, se desplace o se actualice automáticamente (como sliders, carruseles o banners animados) por más de **5 segundos** debe contar con controles accesibles de pausa, parada u ocultación.
*   **Regla 6.3: [UX/UI] [Dev] Elementos al Pasar el Puntero o Enfocar (Criterio [1.4.13 - AA](https://www.w3.org/WAI/WCAG22/Understanding/content-on-hover-or-focus.html)).** Si un componente visual (ej. tooltip o menú secundario) se activa mediante pasar el cursor (`hover`) o enfocar (`focus`):
    1.  El usuario debe poder descartar el contenido sin mover el cursor (ej. pulsando la tecla `ESC`).
    2.  El puntero del ratón debe poder posicionarse sobre el nuevo contenido sin que este se cierre de forma abrupta.
    3.  Debe permanecer visible de forma persistente hasta que el foco o cursor se retiren de forma explícita.
*   **Regla 6.4: [UX/UI] [Dev] Frecuencia de Destellos (Criterios [2.3.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html) y [2.3.2 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes.html)).** Ningún elemento visual de la interfaz puede parpadear, brillar o destellar **más de 3 veces en un período de un segundo** para evitar crisis epilépticas inducidas.
*   **Regla 6.5: [UX/UI] Animación Vestibular (Criterio [2.3.3 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html)).** El usuario debe contar con un mecanismo para desactivar animaciones que simulen movimiento espacial o profundidad física (como efectos parallax o scroll complejo), a menos que sean estrictamente esenciales.
    *   *Heurística para el Agente:* Respetar siempre la directiva CSS de reducción de movimiento del sistema operativo del usuario. El agente debe asegurar que el diseño reaccione dinámicamente anulando o suavizando transiciones y efectos visuales.
        ```css
        @media (prefers-reduced-motion: reduce) {
          * {
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.01ms !important;
            scroll-behavior: auto !important;
          }
        }
        ```
*   **Regla 6.6: [Dev] Cambios de Contexto sin Consentimiento (Criterios [3.2.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/on-focus.html), [3.2.2 - A](https://www.w3.org/WAI/WCAG22/Understanding/on-input.html) y [3.2.5 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/change-on-request.html)).** Enfocar un elemento o alterar el valor de un campo interactivo (como seleccionar un elemento de un desplegable o rellenar un input) no debe disparar automáticamente un cambio de contexto (como el envío automático del formulario, apertura de una ventana nueva o redireccionamiento) a menos que se haya advertido al usuario explícitamente de forma previa.

---

## 7. Lectura, Semántica Nativa y Multimedia

*   **Regla 7.1: [Dev] Configuración del Idioma (Criterios [3.1.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/language-of-page.html) y [3.1.2 - AA](https://www.w3.org/WAI/WCAG22/Understanding/language-of-parts.html)).** El idioma principal del documento debe especificarse correctamente mediante el atributo `lang` en el nodo HTML. Cualquier sección secundaria redactada en un idioma diferente debe especificar su propio atributo `lang` correspondiente.
*   **Regla 7.2: [PO/PM] [UX/UI] Comprensión y Legibilidad (Criterios [3.1.3 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/unusual-words.html), [3.1.4 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/abbreviations.html) y [3.1.5 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/reading-level.html)).** Facilitar mecanismos (glosarios, tooltips explicativos) para definir palabras inusuales, modismos o acrónimos. Si el contenido de texto requiere destrezas lectoras más avanzadas que la educación secundaria básica, se debe adjuntar un resumen o versión simplificada complementaria en formato de lectura accesible.
*   **Regla 7.3: [Dev] Alternativas de Texto Equivalentes (Criterio [1.1.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/non-text-content.html)).** Todas las imágenes no decorativas deben disponer de una alternativa textual en el atributo `alt` que represente con exactitud su función o contenido. Las imágenes puramente decorativas deben forzar un atributo alt vacío (`alt=""`) o poseer el rol `role="presentation"` para que las tecnologías de asistencia las ignoren de manera limpia.
*   **Regla 7.4: [PO/PM] Multimedia Sincronizada (Criterios [1.2.1](https://www.w3.org/WAI/WCAG22/Understanding/audio-only-and-video-only-prerecorded.html) a [1.2.9](https://www.w3.org/WAI/WCAG22/Understanding/audio-only-live.html) - Niveles A a AAA).** Los archivos de audio o de video pregrabados o en directo deben incorporar, según corresponda a su nivel de conformidad: transcripciones escritas accesibles, subtítulos descriptivos completos para personas con discapacidad auditiva, audiodescripción adicional en los huecos de voz o interpretación de lengua de signos.
*   **Regla 7.5: [PO/PM] [Dev] Control y Niveles de Audio (Criterios [1.4.2 - A](https://www.w3.org/WAI/WCAG22/Understanding/audio-control.html) y [1.4.7 - AAA](https://www.w3.org/WAI/WCAG22/Understanding/low-or-no-background-audio.html)).** Si se inicia la reproducción automática de audio que dure más de **3 segundos**, el usuario debe tener una opción directa de pausar o ajustar su volumen de forma independiente al volumen general del sistema operativo.
*   **Regla 7.6: [Dev] Estructura de Información y Relaciones (Criterios [1.3.1 - A](https://www.w3.org/WAI/WCAG22/Understanding/info-and-relationships.html) y [1.3.2 - A](https://www.w3.org/WAI/WCAG22/Understanding/meaningful-sequence.html)).** La estructura lógica, las relaciones y agrupaciones visuales presentadas en la pantalla deben reproducirse fielmente de manera programática en el árbol de accesibilidad mediante el uso estricto de marcado semántico nativo (encabezados `<h1>-<h6>`, contenedores estructurales como `<main>`, `<nav>`, `<aside>`, `<header>`, y tablas de datos estructuradas con `<th>` y `<td>`). 
  * * *Heurística para el agente:* El orden de los elementos en el código HTML debe coincidir estrictamente con la secuencia de comprensión humana lógica y directa.

---

# Anexo: Reglas Específicas de Accesibilidad para Aplicaciones Móviles (iOS / Android)

Este anexo unifica y complementa las normativas técnicas, de hardware y de usabilidad móvil nativas, integrando directrices de accesibilidad específicas para dispositivos móviles que amplían los principios de las WCAG generales.

## 11. Implementación Semántica Nativa (iOS y Android)

*   **Regla 11.1: [Dev] Propiedades Descriptivas Base.** Todo componente interactivo o informativo debe programarse con etiquetas descriptivas para las herramientas de apoyo (VoiceOver/TalkBack).
  * *Heurística para el agente:* Al generar vistas móviles, se deben separar estrictamente las implementaciones según la plataforma.
    *   *Directrices de Implementación:*
        *   **En iOS (SwiftUI):** Configurar `accessibilityLabel(_:)` (descripción del elemento) y `accessibilityHint(_:)` (acción resultante).
        *   **En Android (Compose):** Dentro del modificador `semantics`, emplear `contentDescription` para alternativas textuales de imágenes/iconos, y `stateDescription` para notificar estados activos.
    *   *Ejemplo de Código:*
        ```swift
        // SwiftUI - Correct implementation of accessibility labels
        Button(action: { self.playMusic() }) {
            Image(systemName: "play.fill")
        }
        .accessibilityLabel("Play")
        .accessibilityHint("Starts playing the current audio track")
        ```
        ```kotlin
        // Jetpack Compose - Correct implementation of accessibility labels
        IconButton(onClick = { playMusic() }) {
            Icon(
                imageVector = Icons.Default.PlayArrow,
                contentDescription = stringResource(R.string.accessibility_play_button)
            )
        }
        ```
*   **Regla 11.2: [Dev] Contexto de Componentes Personalizados.** Si se desarrolla un componente personalizado no estándar, debe asignársele explícitamente su rol y rasgos semánticos nativos.
    *   *Directrices de Implementación:*
        *   **En iOS (SwiftUI):** Emplear `.accessibilityAddTraits(_:)` (ej. pasándole `.isButton` o `.isHeader`).
        *   **En Android (Compose):** Definir la propiedad `role` en el bloque de `semantics` (ej. `Role.Button`) y utilizar `heading()` para encabezados.
*   **Regla 11.3: [Dev] Agrupación de Vistas.** Para evitar lecturas fragmentadas por parte de los lectores de pantalla, las subvistas contiguas que componen un único bloque lógico de información deben agruparse programáticamente.
    *   *Directrices de Implementación:*
        *   **En iOS (SwiftUI):** Usar el modificador `.accessibilityElement(children: .combine)`.
        *   **En Android (Compose):** Utilizar `mergeDescendants = true` en el modificador `semantics` del contenedor padre.
    *   *Ejemplo de Código:*
        ```swift
        // SwiftUI - Grouping views to prevent fragmented screen reader navigation
        VStack(alignment: .leading) {
            Text("Order #12048").font(.headline)
            Text("Status: Shipped").font(.subheadline)
        }
        .accessibilityElement(children: .combine)
        ```
        ```kotlin
        // Jetpack Compose - Grouping elements under a single accessible node
        Column(
            modifier = Modifier.semantics(mergeDescendants = true) {}
        ) {
            Text(text = "Order #12048", style = MaterialTheme.typography.titleMedium)
            Text(text = "Status: Shipped", style = MaterialTheme.typography.bodyMedium)
        }
        ```
*   **Regla 11.4: [Dev] Ocultar Elementos Decorativos.** Los elementos de interfaz que sirvan únicamente como adorno o decoración visual deben ser excluidos del árbol de accesibilidad para no entorpecer la navegación.
    *   *Directrices de Implementación:*
        *   **En iOS (SwiftUI):** Aplicar `.accessibilityHidden(true)`.
        *   **En Android (Compose):** Establecer `contentDescription = null` en las imágenes o usar `importantForAccessibility = IMPORTANT_FOR_ACCESSIBILITY_NO` en vistas tradicionales.

## 12. Navegación, Foco Móvil y Flujo de Usuario

*   **Regla 12.1: [UX/UI] [Dev] Orden de Foco Coherente.** El lector de pantalla debe recorrer la interfaz en un orden secuencial lógico (típicamente de izquierda a derecha y de arriba a abajo). Si el flujo visual o la lógica de negocio requiere un recorrido alternativo, este debe configurarse programáticamente.
    *   *Directrices de Implementación:*
        *   **En iOS (SwiftUI):** Usar `.accessibilitySortPriority(_:)` para alterar el orden relativo.
        *   **En Android (Compose):** Ajustar la navegación mediante propiedades semánticas avanzadas en el árbol del lector.
*   **Regla 12.2: [PO/PM] [Dev] Evitar Recargas Automáticas Intrusivas.** No se deben programar actualizaciones automáticas de pantalla o reordenaciones del lienzo dinámicas sin interacción explícita del usuario, puesto que estas acciones desorientan al lector de pantalla y provocan la pérdida involuntaria del foco.
*   **Regla 12.3: [PO/PM] [UX/UI] Límite de Pasos y Trazabilidad del Flujo.** Cualquier pantalla funcional de la aplicación debe ser accesible en un máximo de **3 pasos** desde la navegación principal. En flujos de proceso largos, el sistema debe indicar la progresión actual (ej. "Paso 2 de 5"), permitiendo la navegación bidireccional ágil (atrás y adelante) para corregir posibles datos erróneos.
  *   *Heurística para el agente:* Para flujos de configuración complejos, se priorizará la división en pasos simples (asistentes o wizards) para reducir la carga cognitiva, asegurando que el agente maquete siempre los controles de navegación hacia atrás de forma accesible.

## 13. Interacción Táctil, Gestos y Micro-Interacciones

*   **Regla 13.1: [PO/PM] [UX/UI] Alternativas para Gestos Complejos.** Los gestos basados en arrastrar, deslizar con múltiples dedos (*swipe* complejo), pinzas de zoom o sacudidas del dispositivo deben disponer siempre de una alternativa simple mediante pulsación única (un solo toque o clic en un control convencional de la interfaz) (Extensión de la **Regla 4.6** general).
*   **Regla 13.2: [PO/PM] [UX/UI] Evitar Gestos de Pulsación Mantenida Obligatorios.** Toda funcionalidad activada por pulsaciones prolongadas (gestos *long-press*) o doble pulsación rápida debe contar con una alternativa basada en clics simples para evitar barreras severas a usuarios con limitaciones motrices.
*   **Regla 13.3: [UX/UI] Instrucciones e Idioma Agnóstico.** Las instrucciones de uso de la aplicación no deben hacer referencia explícita al tipo de interacción física (como "toca dos veces para continuar" o "pulsa enter"). Se deben emplear términos abstractos y orientados a la acción semántica, como "active el botón para continuar".
*   **Regla 13.4: [Dev] Cancelación del Toque en Soltado (Event Up).** Las acciones críticas en botones y zonas táctiles deben dispararse únicamente en el evento de soltar la pantalla (*touch up* / *pointer up*), permitiendo al usuario abortar la acción deslizando el dedo fuera de la zona del botón antes de levantarlo (Extensión de la **Regla 4.5** general).
*   **Regla 13.5: [Dev] No Interferencia con Gestos del Sistema.** La aplicación no debe interferir con la navegación por gestos nativa del sistema operativo móvil (ej. deslizar desde los bordes para volver o desplegar los centros de notificación).

## 14. Diseño de Interfaz y Hardware (Tamaños y Consistencia)

*   **Regla 14.1: [UX/UI] Tamaño Físico del Área Interactiva.** Los elementos táctiles de la interfaz deben configurarse para mantener un tamaño físico de área de interacción de entre **7 y 10 milímetros** por cada lado, preservando una separación mínima de **1 milímetro** entre elementos contiguos para mitigar errores de pulsación accidental (Equivalencia física de la **Regla 4.4** general).
  * *Heurística para el agente:* Dado que el agente no puede medir en milímetros reales sobre el hardware, debe traducir esta regla a unidades de software obligatorias: los elementos interactivos deben medir un mínimo de 44x44 points en iOS (SwiftUI) y un mínimo de 48x48 dp en Android (Jetpack Compose), manteniendo una separación perimetral de al menos 8dp/points respecto a componentes contiguos.
*   **Regla 14.2: [PO/PM] [UX/UI] Alternativa de Iconos a Texto Plano.** Para evitar barreras cognitivas derivadas del uso exclusivo de iconografía, la aplicación debe ofrecer una configuración que permita reemplazar la visualización de iconos por textos planos descriptivos legibles.
*   **Regla 14.3: [UX/UI] [Dev] Respetar Preferencias del Sistema.** La aplicación debe heredar y reaccionar dinámicamente ante los estilos de accesibilidad globales configurados por el usuario en el sistema operativo, tales como tipografías dinámicas (*Dynamic Type* / fuentes de gran tamaño), modos de alto contraste y la paleta de colores oscuros (*Dark Mode*).
*   **Regla 14.4: [UX/UI] Consistencia con las Guías de Diseño Nativas.** El diseño visual debe ceñirse a las directrices de interfaz humanas oficiales de cada plataforma (Apple Human Interface Guidelines para iOS, y Google Material Design para Android) para reducir el esfuerzo cognitivo y la curva de aprendizaje de navegación.

## 15. Entrada de Datos, Autocompletado y Tiempos

*   **Regla 15.1: [Dev] Invocación del Teclado Contextual.** Para optimizar la entrada de datos, el agente debe invocar de forma nativa el tipo de teclado específico correspondiente al formato requerido (ej. mostrar teclado puramente numérico para códigos postales o telefónicos).
    *   *Directrices de Implementación:*
        *   **En iOS (SwiftUI):** Usar el modificador `.keyboardType(_:)` (ej. `.numberPad`).
        *   **En Android (Compose):** Usar `KeyboardOptions` configurando `keyboardType = KeyboardType.Number`.
*   **Regla 15.2: [Dev] Configuración de Autocompletado Nativo.** Facilitar la entrada rápida de datos personales recurriendo a las APIs de autocompletado nativo de cada ecosistema móvil (Extensión de la **Regla 5.1** general).
    *   *Directrices de Implementación:*
        *   **En iOS (SwiftUI):** Usar el modificador `.textContentType(_:)`.
        *   **En Android (Compose):** Emplear el atributo `autofillTypes` dentro del soporte de accesibilidad.
*   **Regla 15.3: [Dev] Habilitación del Portapapeles.** El agente tiene estrictamente prohibido bloquear las acciones nativas de copiar, cortar y pegar texto en los campos de edición dentro de la aplicación móvil.
*   *Heurística para el agente:* Respetar siempre el comportamiento nativo del sistema. El agente no debe aplicar modificadores ni generar código que anule o limite las acciones de copiar, cortar, pegar o la apertura de menús en los campos de texto.
*   **Regla 15.4: [Dev] Retraso de Repetición del Teclado.** En flujos de entrada que procesen interacción directa con teclado de hardware o virtual, se debe poder configurar un tiempo de retraso para repeticiones de pulsación continuas de al menos **2 segundos**, y un margen de tolerancia para descartar pulsaciones repetidas por error de al menos **0.5 segundos**.
*   **Regla 15.5: [PO/PM] Ampliación Excepcional de Tiempos.** Cuando el sistema establezca límites de tiempo transaccionales (ej. pasarelas de pago o autenticaciones), debe proveerse al usuario la posibilidad de extender manualmente dicho plazo hasta un máximo de **24 horas**, salvaguardando escenarios de seguridad bancaria o legal críticos (Extensión de la **Regla 6.1** general).

## 16. Sensores, Biometría y Alternativas de Salida

*   **Regla 16.1: [PO/PM] [Dev] Canal Alternativo a la Respuesta Háptica.** No se deben comunicar eventos, errores o estados críticos exclusivamente mediante vibraciones o respuestas hápticas. Dispositivos sin motor de vibración integrado (como las tabletas) requieren de forma obligatoria que se asocie una alternativa de alerta sonora o visual legible. Al programar confirmaciones de éxito o alertas de error críticas, el agente debe asegurar que la respuesta háptica vaya SIEMPRE acompañada de una actualización visual en la UI (como un cambio de estado en un componente) o mediante el sistema de notificaciones sonoras.
*   **Regla 16.2: [PO/PM] [Dev] Alternativa a la Autenticación Biométrica.** Los sistemas de seguridad biométrica (FaceID, TouchID o reconocimiento de huella en Android) jamás deben configurarse como el único canal de acceso. El sistema debe exigir siempre una alternativa convencional basada en texto o patrones (PIN, contraseña o frase de paso).
*   **Regla 16.3: [Dev] Retroalimentación de Teclas de Bloqueo.** Al activar o desactivar controles persistentes de estado físico del sistema (como "Bloq Mayús" en teclados asociados), la app debe emitir alertas auditivas o vibraciones de estado que informen al usuario sin necesidad de verificación visual.

## 17. Multimedia, Subtítulos y Comunicaciones en Tiempo Real

*   **Regla 17.1: [Dev] Estilización y Personalización Nativa de Subtítulos.** Los reproductores multimedia no deben limitarse a incrustar subtítulos quemados en la imagen; deben permitir el reajuste dinámico de su tipografía, tamaño de fuente y color del contenedor por parte del usuario.
    *   *Directrices de Implementación:*
        *   **En iOS:** Integrar `AVTextStyleRule` en el controlador `AVPlayer`.
        *   **En Android:** Utilizar la clase `CaptionStyleCompat` junto con el componente `SubtitleView` de `Media3 ExoPlayer`.
*   **Regla 17.2: [Dev] Calidad Técnica en Canales de Comunicación Bidireccional.** Los canales de videollamada integrados deben garantizar un límite superior de respuesta de audio de al menos **7000 Hz**, y una transmisión mínima de vídeo de calidad **QVGA** a una cadencia de al menos **20 fotogramas por segundo**.
*   **Regla 17.3: [Dev] Soporte de RTT e Identificación de Llamadas.** Los sistemas de telefonía o videollamada nativos integrados en la aplicación deben soportar tecnología RTT (*Real-Time Text*) para enviar texto en tiempo real, así como proporcionar información sobre el identificador de la llamada entrante en texto claro procesable.

## 18. Documentación y Soporte

*   **Regla 18.1: [PO/PM] Declaración de Accesibilidad Móvil Integrada.** La aplicación móvil debe incluir un apartado accesible dentro de su menú de ayuda o ajustes que contenga la Declaración de Accesibilidad del producto y especifique el nivel de conformidad implementado.
*   **Regla 18.2: [PO/PM] [Dev] Canal de Reporte de Incidencias de Accesibilidad.** Disponer de un canal de comunicación directo, rápido y accesible (formulario, email directo o chat de soporte) concebido específicamente para que los usuarios puedan alertar al equipo de desarrollo sobre incidencias o barreras de accesibilidad encontradas durante el uso de la aplicación móvil.