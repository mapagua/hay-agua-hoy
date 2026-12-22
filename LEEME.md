# ¿Hay agua hoy?

Página que enseña los cortes de agua programados en Lanzarote y La Graciosa, pueblo a pueblo, con un mapa. Opcionalmente recoge avisos anónimos de vecinos sin agua.

## Qué hay en esta carpeta

| Archivo o carpeta | Para qué sirve |
|---|---|
| `index.html` | La página entera: textos, diseño y funcionamiento. No carga nada de otros sitios. |
| `datos/calendario.json` | Los cortes programados. Se actualiza solo dos veces al día desde la web oficial. |
| `datos/localidades.json` | La lista de pueblos y dónde va cada punto en el mapa. |
| `datos/costa.json` | El contorno de Lanzarote y La Graciosa, trazado sobre la ortofoto de GRAFCAN. |
| `datos/isla.json` | Las cifras de «El agua de la isla», cada una con su fuente. |
| `manifest.webmanifest`, `icono*.png`, `icono.svg` | Permiten añadir la página a la pantalla de inicio del móvil como si fuera una app. |
| `idiomas.html` | Versión corta en inglés, alemán y francés. |
| `cuadro.html` | El cuadro con los cortes de hoy que otras webs pueden poner en su página. |
| `datos/suscripcion/` | Un calendario por pueblo, para apuntarse desde el móvil. Se crean solos después de cada lectura. |
| `sw.js` | Guarda en el móvil una copia de la página y del último calendario, para poder abrirla sin cobertura. |
| `compartir.png` | La imagen que sale al pasar el enlace por WhatsApp o redes. |
| `herramientas/actualizar_calendario.py` | Lee el calendario de la web oficial y actualiza `datos/`. |
| `herramientas/suscripcion.py` | Crea los calendarios de `datos/suscripcion/`. Lo llama el lector. |
| `herramientas/importar_pdf.py` | Carga el PDF mensual del calendario oficial. |
| `.github/workflows/actualizar.yml` | Hace que GitHub ejecute el lector de la web dos veces al día. |

## Cómo se actualiza el calendario

### El lector de la web oficial

En la pestaña «Actions». Si sale un aviso, pulsa «I understand my workflows, go ahead and enable them». Después abre «Actualizar calendario» y pulsa «Run workflow».

- Si termina en verde, el calendario se actualizará solo cada día y no tendrás que cargar PDF.
- Si falla porque el `robots.txt` no deja leer la web, o porque no encuentra cortes, queda la vía del PDF.
- Si falla al guardar, ve a «Settings» → «Actions» → «General» → «Workflow permissions» y marca lectura y escritura.

### Si el lector no funciona: un PDF al mes

Al empezar cada mes, descarga de la web oficial el PDF «Calendario mensual de suspensiones programadas» y cárgalo:

- En un ordenador con Python: `pip install pdfplumber` y luego `python3 herramientas/importar_pdf.py el_archivo.pdf`. Sube a GitHub los archivos de `datos/` que cambien.
- Si no tienes Python a mano, cualquier persona con un ordenador puede hacerlo en cinco minutos.

Mientras falte el calendario del mes en curso, la página lo avisa arriba.

## Avisos de vecinos

Los avisos van a un servidor aparte, un Worker de Cloudflare con una base de datos D1. Si el servidor falla, la página sigue funcionando con el calendario oficial. Su dirección está en `index.html`, en `api` y en la línea `Content-Security-Policy`; tienen que coincidir.

### Reglas

- Tres respuestas posibles y un pueblo de una lista cerrada. No hay texto libre, fotos ni contacto.
- Quien no tiene agua puede decir desde cuándo: hoy, desde ayer o desde anteayer.
- De momento basta un aviso para que un pueblo salga en el mapa, porque todavía avisa poca gente. Para exigir más, se añade en el Worker la variable `UMBRAL` con el número, por ejemplo `3`. La página cambia sola los textos y el mapa, y la regla se aplica también a los días ya guardados.
- Los avisos salen siempre como «sin comprobar», con otra forma y otro color, y no se mezclan con los cortes oficiales.
- Desde una misma conexión solo se puede avisar una vez cada media hora de cada pueblo. Hay también un máximo de avisos por pueblo y hora.
- Solo se guarda cuántos avisos hay de cada tipo por pueblo y día. La IP no se guarda. La marca cifrada que impide repetir se borra a la media hora, y la clave con la que se hace, al día siguiente.
- Los mensajes del buzón se borran a los 90 días.

Límite conocido: quien cambia de conexión puede avisar otra vez. No tiene arreglo sin pedir datos a la gente.

## Qué está probado y qué no

- La página está probada en un navegador de ordenador, también con tamaño de móvil: respuesta por pueblo, mapa, avisos, semana, letra grande, cambio de mes y apertura sin conexión.
- El contorno de la isla tiene un error de posición de hasta 1 km. Los puntos de los pueblos están puestos a mano y son aproximados.
- Sin punto en el mapa: Barranco de las Truchas y Los Roferos.

## Licencia de los datos

- Calendario de cortes: publicado por el servicio de aguas en su web.
- Contorno de la isla: trazado sobre la ortofoto de IDECanarias (GRAFCAN). Fuente: Gobierno de Canarias. Licencia CC BY 3.0, que permite reutilizar y adaptar citando la fuente y sin dar a entender que el Gobierno de Canarias respalda el proyecto.
- Cifras de «El agua de la isla»: Centro de Datos del Cabildo de Lanzarote y las fuentes que se citan en `datos/isla.json` y en la propia página.
