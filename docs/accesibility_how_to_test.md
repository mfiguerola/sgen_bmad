---
# Configuración global para agentes de testing de accesibilidad
testing_engine: "axe-core"                # Herramienta automatizada de base recomendada para el agente
supported_environments: ["web", "mobile"] # Entornos de test evaluables
auto_rules_only: false                    # Si es true, el agente ignorará los bloques [Manual]. Si es false y el agente opera de forma 100% autónoma, debe exportar los puntos [Manual] como un reporte de tareas pendientes (Backlog) para el equipo humano sin bloquear el pipeline.
---

# Guía Práctica de Pruebas de Accesibilidad (How to test)
**Dirigido a los Agentes de QA, Desarrollo y Auditoría de Software**

Esta guía detalla los métodos, comandos y criterios técnicos estructurados de forma algorítmica para que un agente de IA pueda evaluar e identificar fallos de accesibilidad en interfaces digitales mediante pruebas automatizadas (`[Auto]`) y auditorías semi-manuales asistidas (`[Manual]`).

---

## 1. Pruebas de Teclado y Foco (Keyboard & focus)

La accesibilidad por teclado es el prerrequisito para interactuar con lectores de pantalla. Si un control no es operable con teclado, resultará inaccesible para productos de apoyo.

*   **Regla de oro:** Ejecutar el flujo de prueba completo de la pantalla utilizando exclusivamente el teclado.
*   **Atajos Teclado Estándar (Procedimiento del Agente):**
    *   `Tab` / `Shift + Tab`: Avanzar / retroceder entre controles interactivos.
    *   `Flechas de Dirección`: Desplazar vistas, navegar por listas bidimensionales o de selección única.
    *   `Enter` / `Espacio`: Accionar enlaces y botones, o conmutar estados de inputs.
    *   `Escape`: Ocultar modales, tooltips o elementos dinámicos flotantes.

### Métodos de Auditoría para el Agente
*   **Regla 1.1: [Manual] Foco Visual.** El agente debe verificar visualmente que al interactuar con `Tab`, cada elemento enfocado resalte mediante un indicador de foco altamente visible (contraste mínimo de **3:1** contra el fondo circundante).
*   **Regla 1.2: [Auto] Cero Trampas de Foco.** El agente evaluador debe simular la navegación secuencial completa y validar que el foco nunca quede atrapado indefinidamente dentro de un contenedor.
    *   *Regla Axe-core:* `focus-order-semantics` / `tabindex`.
*   **Regla 1.3: [Manual] Orden Lógico del Foco.** El recorrido secuencial debe respetar el orden lógico de lectura visual (de izquierda a derecha y de arriba a abajo en sistemas occidentales).
*   **Regla 1.4: [Auto] [Manual] Navegación sin Cambios de Contexto.** Validar que el mero hecho de enfocar un control (evento `focus`) o modificar una selección (evento `change`) no desencadene redirecciones automáticas o envíos de formulario sin confirmación.
    *   *Regla Axe-core:* `meta-refresh`.
*   **Regla 1.5: [Dev] Enlaces de Salto (*Skip links*).** Páginas con cabeceras o barras de navegación repetitivas deben incorporar un enlace para "saltar al contenido" al inicio del árbol DOM.

---

## 2. Formularios (Forms)

Asegurar la accesibilidad técnica y la trazabilidad de inputs, checkboxes, switches, botones de radio y selectores.

### Métodos de Auditoría para el Agente
*   **Regla 2.1: [Auto] Etiquetas y Nombre Accesible.** Cada elemento de entrada debe disponer de una etiqueta descriptiva permanente asociada formalmente (`<label for="id">`, `aria-label` o `aria-labelledby`).
    *   *Heurística del Agente:* Los atributos de tipo `placeholder` no computan como etiquetas accesibles válidas.
    *   *Regla Axe-core:* `label` / `input-button-name`.
*   **Regla 2.2: [Auto] Agrupación Semántica.** Los bloques de selección múltiple lógica (como grupos de botones de radio) deben agruparse programáticamente para proporcionar un contexto unificado al lector de pantalla.
    *   *Regla Axe-core:* `fieldset`.
*   **Regla 2.3: [Auto] Indicador de Obligatoriedad.** Los inputs requeridos deben indicarse de forma explícita mediante los atributos nativos de marcado HTML (`required` o `aria-required="true"`).
    *   *Regla Axe-core:* `aria-required-attr`.
*   **Regla 2.4: [Auto] [Dev] Notificación de Errores de Validación.** Al disparar una validación fallida, el campo debe actualizar su atributo `aria-invalid="true"` y referenciar el mensaje explicativo del error mediante el atributo `aria-describedby`.
    *   *Regla Axe-core:* `aria-valid-attr-value`.

---

## 3. Imágenes (Images)

Las herramientas de análisis estático detectan la presencia de atributos `alt`, pero requieren supervisión para determinar la calidad y precisión del texto alternativo.

### Métodos de Auditoría para el Agente
*   **Regla 3.1: [Auto] Imágenes Informativas.** Deben poseer una descripción alternativa textual precisa y concisa en el atributo `alt`.
    *   *Regla Axe-core:* `image-alt`.
*   **Regla 3.2: [Auto] Imágenes Decorativas.** Deben incorporar forzosamente un atributo alternativo vacío (`alt=""`) o el rol semántico `role="presentation"` para que el lector de pantalla las ignore de forma limpia.
    *   *Regla Axe-core:* `image-alt` (valida la presencia física del atributo, no que esté vacío).
*   **Regla 3.3: [Manual] Imágenes Funcionales.** En imágenes que actúan como enlaces o botones (ej. un icono de papelera para borrar), el atributo `alt` debe describir la acción que se va a desencadenar ("Borrar elemento"), no la descripción del gráfico visual.
*   **Regla 3.4: [Auto] Imágenes de Texto.** Salvo motivos corporativos estrictos (logos), no se debe renderizar texto dentro de imágenes de mapas de bits.

---

## 4. Lectores de Pantalla (Screen readers)

### Protocolo de Prueba para el Agente
1.  **Navegación secuencial:** Apagar la interacción por ratón y simular el uso de las *flechas de dirección* de un teclado físico para leer linealmente el flujo de textos y encabezados.
2.  **Móviles (VoiceOver/Talkback):** Usar el flujo gestual basado en deslizar el dedo hacia los lados (*swipe*) para saltar secuencialmente por los elementos de interfaz, en lugar de tocar puntos dispersos.
3.  **Configuraciones de Sistema:**
    *   **NVDA (Windows):** Emplea modo *Browse* (navegación por flechas en todo el árbol de nodos) y modo *Focus* (interacción directa dentro de formularios al pulsar `Enter`).
    *   **VoiceOver (macOS):** Utilizar Safari como navegador recomendado de prueba. Validar que los estados inactivos se anuncien de forma inequívoca (ej. "Atenuado" o *Dimmed*).

---

## 5. Color y Contraste (Color & contrast)

### Métodos de Auditoría para el Agente
*   **Regla 5.1: [Auto] Contraste Mínimo de Texto.** Validar programáticamente los siguientes ratios mínimos:
    *   Texto regular (menor de 18pt/24px): **4.5:1** (Nivel AA) o **7:1** (Nivel AAA).
    *   Texto grande (mayor de 18pt/24px o 14pt/18.66px negrita): **3:1** (Nivel AA) o **4.5:1** (Nivel AAA).
    *   *Regla Axe-core:* `color-contrast`.
*   **Regla 5.2: [Auto] Contraste de Interfaz de Usuario.** Los elementos activos significativos (bordes de input, iconos que denotan estado o botones enfocados) deben mantener un contraste de al menos **3:1** frente al fondo adyacente.
    *   *Regla Axe-core:* `color-contrast-enhanced`.
*   **Regla 5.3: [Manual] Color como Única Vía de Información.** Comprobar que ninguna alerta, estado crítico o leyenda dependa exclusivamente del color para su correcta interpretación (ej. añadir tramas a diagramas u ofrecer textos descriptivos anexos).

---

## 6. Enlaces y Botones (Links & Buttons)

La diferencia arquitectónica entre enlaces y botones rige la interacción correcta de un producto de apoyo.

### Métodos de Auditoría para el Agente
*   **Regla 6.1: [Auto] Distinción Arquitectónica de Elementos.**
    *   **Enlace (`<a>`):** Su función semántica es la navegación. Debe poseer un atributo `href` válido y redirigir al usuario hacia un destino externo o interno de la aplicación.
    *   **Botón (`<button>`):** Su función semántica es la ejecución de acciones en la pantalla actual (ej. enviar formularios, interactuar con sliders o abrir paneles flotantes).
    *   *Regla Axe-core:* `link-name` / `button-name`.
*   **Regla 6.2: [Auto] Controles Deshabilitados.** Los controles que se encuentren inactivos pero visibles deben declararse programáticamente utilizando el atributo `aria-disabled="true"`.
    *   *Regla Axe-core:* `aria-allowed-attr`.

---

## 7. Automatización de Pruebas (Developer Reference)

A continuación, se detalla un script de test automatizado de referencia utilizando **Playwright** y la biblioteca oficial **@axe-core/playwright** en NodeJS, concebido para que un agente de desarrollo lo inyecte directamente en las tareas de integración continua:

```javascript
import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

test.describe('Accessibility Compliance Suite', () => {
    test('Should pass automated WCAG 2.2 AA accessibility checks', async ({ page }) => {
        // Navigate to the target application screen
        await page.goto('http://localhost:3000/dashboard');
        
        // Wait for dynamic components or asynchronous data to render fully
        await page.waitForSelector('main');

        // Run the automated Axe testing engine
        const accessibilityScanResults = await new AxeBuilder({ page })
            .withTags(['wcag2a', 'wcag2aa', 'wcag22aa'])
            .analyze();

        // Validate that no violations are detected
        expect(accessibilityScanResults.violations).toEqual([]);
    });
});
```

---

## 8. Checklist de Validación Manual de Accesibilidad (AA / AAA)

Esta checklist estructurada reúne todos los criterios de validación manual organizados por los cuatro principios de la WCAG 2.2. Los agentes evaluadores de IA deben recorrer y verificar estos puntos de forma interactiva (usando el formato de marcas `[x]` para completados) dependiendo del nivel definido en el parámetro `target_conformity` del proyecto.

### Principio 1: Perceptible

#### A. Texto Alternativo (Alt Text)
*   [ ] **[AA]** Todas las imágenes relevantes e informativas poseen texto alternativo descriptivo.
*   [ ] **[AA]** Las imágenes puramente decorativas están marcadas como vacías (`alt=""`) o con el rol `presentation`.
*   [ ] **[AA]** Los videos interactivos cuentan con descripciones o alternativas textuales correspondientes.
*   [ ] **[AAA]** Todos los gráficos complejos (diagramas, infografías, dashboards) tienen descripciones detalladas fuera de la imagen en texto accesible cercano (ej. una tabla de datos).

#### B. Contenido Multimedia
*   [ ] **[AA]** Todos los videos pregrabados con audio disponen de subtítulos sincronizados.
*   [ ] **[AA]** Los contenidos basados únicamente en audio disponen de una transcripción textual completa.
*   [ ] **[AA]** Se proporcionan audiodescripciones para videos que contienen información visual crítica no descrita en el diálogo principal.
*   [ ] **[AAA]** Todos los videos pregrabados disponen de audiodescripciones extendidas integradas.
*   [ ] **[AAA]** Todo el contenido multimedia transmitido en vivo posee subtítulos en tiempo real y audiodescripciones simultáneas.

#### C. Contenido Adaptable
*   [ ] **[AA]** El contenido de la pantalla puede leerse, interpretarse y comprenderse sin depender exclusivamente del color.
*   [ ] **[AA]** Los gráficos o diagramas visuales cuentan con una descripción textual equivalente adyacente.

#### D. Legibilidad Visual y Contraste
*   [ ] **[AA]** El ratio de contraste entre el texto y el fondo es de al menos **4.5:1** para texto normal y **3:1** para texto grande.
*   [ ] **[AAA]** El ratio de contraste es de al menos **7:1** para texto normal y **4.5:1** para texto grande.
*   [ ] **[AAA]** Se evita por completo el uso de imágenes de texto, excepto cuando la tipografía sea estrictamente esencial (ej. logotipos corporativos).

#### E. Presentación de la Información
*   [ ] **[AAA]** Todo contenido basado puramente en audio (como podcasts) dispone de una transcripción textual detallada y estructurada.

#### F. Elementos Distinguibles y Control
*   [ ] **[AA]** El contenido de la interfaz es escalable y redimensionable hasta un **200%** de zoom sin pérdida de funcionalidad o distorsión del diseño.
*   [ ] **[AA]** Los audios o videos no se reproducen de forma automática. De hacerlo, el usuario dispone de un control inmediato para pausar, silenciar o detener la reproducción.

#### G. Cambios en la Presentación Visual
*   [ ] **[AA]** El diseño tolera la personalización del espaciado de texto, interlineado y tamaño de fuente del usuario sin que se solapen textos o se pierda información.

---

### Principio 2: Operable

#### A. Teclado
*   [ ] **[AA]** Toda la funcionalidad e interactividad del sistema es operable de forma exclusiva mediante el teclado de hardware.
*   [ ] **[AA]** No existen trampas de teclado (ninguna área o componente bloquea o confina el foco permanentemente).
*   [ ] **[AAA]** Cualquier funcionalidad de la interfaz operable por gestos táctiles complejos o agitación física puede ejecutarse de forma alternativa únicamente con el teclado.

#### B. Control de Límites de Tiempo
*   [ ] **[AA]** Los usuarios cuentan con controles para ajustar, apagar o recibir advertencias de expiración de límites de tiempo transaccionales.
*   [ ] **[AA]** El contenido que se desplaza, parpadea o actualiza por más de **5 segundos** cuenta con mecanismos accesibles de pausa y parada.
*   [ ] **[AAA]** No se establecen límites de tiempo para completar las tareas del sistema, o se ofrece una alternativa explícita para eliminarlos sin presiones de tiempo.

#### C. Prevención de Crisis Visuales (Convulsiones)
*   [ ] **[AA]** No hay contenidos, animaciones o elementos parpadeantes en pantalla con una frecuencia superior a tres destellos por segundo.

#### D. Animaciones y Movimiento
*   [ ] **[AAA]** Cualquier animación decorativa o movimiento repetitivo de la pantalla puede desactivarse opcionalmente por el usuario para evitar distracciones o mareos vestibulares.

#### E. Navegación y Orientación
*   [ ] **[AA]** Existe un mecanismo visible para saltar bloques de navegación repetitivos (skip-links) al inicio de la página.
*   [ ] **[AA]** Cada página o pantalla del sistema cuenta con un título descriptivo y estructurado (`<title>`).
*   [ ] **[AA]** El indicador de foco visual al navegar por teclado es claro, evidente y mantiene alto contraste.
*   [ ] **[AA]** Los enlaces poseen un propósito y destino identificables directamente por su texto o contexto programático.
*   [ ] **[AAA]** Se proporciona un índice detallado o tabla de contenidos estructurada para todos los documentos de lectura extensos o de arquitectura de información compleja.
*   [ ] **[AAA]** Los usuarios cuentan con mecanismos avanzados para saltar directamente a secciones principales e importantes de la pantalla (más allá del skip-link general de navegación).

---

### Principio 3: Comprensible

#### A. Legibilidad del Contenido
*   [ ] **[AA]** El contenido utiliza un lenguaje directo, claro y sencillo en la medida de lo posible.
*   [ ] **[AA]** Se facilitan definiciones o explicaciones en pantalla para jergas, modismos o términos especializados.
*   [ ] **[AAA]** El texto está redactado a un nivel de lectura inferior al de la educación secundaria. Para temas más complejos, se incluye un resumen o versión simplificada complementaria.
*   [ ] **[AAA]** Se incluye un glosario de términos accesible y navegable para palabras poco comunes o tecnicismos de la industria.

#### B. Comportamiento Predecible
*   [ ] **[AA]** Los enlaces que inician navegación hacia nuevas pestañas o ventanas del navegador informan visual y programáticamente de este comportamiento.
*   [ ] **[AA]** Los menús y barras de navegación son coherentes y aparecen en la misma ubicación en todo el producto.
*   [ ] **[AA]** Los componentes interactivos se comportan de manera predecible (enfocar un campo no altera el contexto ni envía información automáticamente).
*   [ ] **[AAA]** Los formularios complejos incorporan explicaciones detalladas en tiempo real y sugerencias claras sobre cómo rellenar los datos.
*   [ ] **[AAA]** Las características de autocompletado y predicción del texto de los campos pueden desactivarse opcionalmente a petición del usuario.

#### C. Asistencia en la Entrada de Datos e Instrucciones
*   [ ] **[AA]** Los errores detectados en formularios se identifican con precisión y se explican de forma textual al usuario de forma accesible.
*   [ ] **[AA]** Se ofrecen sugerencias automatizadas de corrección para errores ortográficos o de formato en tiempo real al rellenar inputs.
*   [ ] **[AA]** Los campos e inputs disponen de etiquetas textuales asociadas de forma inequívoca en pantalla.

#### D. Prevención de Errores Críticos
*   [ ] **[AAA]** Para cualquier entrada de formulario o transacción, se proporciona una pantalla de revisión detallada y la opción de deshacer o modificar los datos de forma sencilla antes del envío final.
*   [ ] **[AAA]** Se proporcionan instrucciones contextuales detalladas sobre cómo solucionar errores de validación en pantallas con transacciones complejas o flujos legales.

---

### Principio 4: Robusto

#### A. Compatibilidad Técnica
*   [ ] **[AA]** El código base del sitio respeta los estándares web (etiquetas válidas, sin IDs duplicados) y aplica roles y atributos ARIA de forma correcta.
*   [ ] **[AA]** Las interfaces son compatibles con versiones recientes de productos de apoyo, lectores de pantalla (NVDA, VoiceOver) y navegadores web estándar.
*   [ ] **[AA]** Todos los controles y formularios están correctamente etiquetados para que las tecnologías de asistencia los analicen sin fragmentación.
*   [ ] **[AAA]** Los componentes interactivos personalizados complejos (widgets, sliders custom) tienen un mapeo de semántica ARIA minucioso y simulan los patrones de teclado nativos de manera compatible con los lectores de pantalla.

#### B. Estructura y Marcado Semántico
*   [ ] **[AA]** Los encabezados de sección (`<h1>` a `<h6>`) siguen una jerarquía lógica, ordenada y secuencial libre de saltos de nivel.
*   [ ] **[AA]** Las listas de datos se implementan mediante contenedores semánticos nativos (`<ul>`, `<ol>`, `<dl>`).
*   [ ] **[AA]** Los elementos de control interactivos poseen roles adecuados que distinguen inequívocamente botones de enlaces.

#### C. Estados Dinámicos
*   [ ] **[AAA]** Se transmite información explícita y asíncrona sobre el estado de cualquier widget de interfaz personalizado (activado/desactivado, seleccionado/no seleccionado, expandido/contraído) de forma accesible.

---

### Aspectos de Evaluación Avanzada (AAA & Manual)

*   [ ] **[Manual] Pruebas con Usuarios Reales:** Se planifican y ejecutan ciclos de prueba manuales con personas que presentan discapacidades (visuales, auditivas, motrices y cognitivas) para validar la usabilidad real del sistema.
*   [ ] **[Auto + Manual] Pruebas Instrumentadas:** Combinar el uso de linters estáticos automáticos (`axe-core`, `Lighthouse`) para detectar la estructura técnica base, complementándose con pruebas manuales minuciosas para los criterios AAA.
*   [ ] **[Manual] Interacción por Voz:** Comprobar que en entornos que soportan interacción por comandos de voz, los usuarios con discapacidades de habla o limitaciones auditivas dispongan de un canal de control alternativo equivalente.