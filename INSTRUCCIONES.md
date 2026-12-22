# Reels automáticos · versión 2

Abrí PowerShell en esta carpeta. El motor local de montaje usa Python, Pillow, NumPy y FFmpeg. Los comandos de HyperFrames siguen disponibles por separado.

- npm.cmd run producir repite el catálogo, el análisis de referencias, la búsqueda y la exportación del montaje aprobado de cuatro imanes.
- npm.cmd run reel regenera A y B con los ajustes de PROYECTOS/cuatro-imanes/reel.json. Agregá -- --variante B para una sola versión o -- --cpu para codificar por software.
- npm.cmd run buscar -- "imanes" "alimentación" devuelve coincidencias en seleccion.json. El buscador ignora tildes, descarta algunas repeticiones, cuentas regresivas y pausas, y prioriza tomas verticales. Agregá --transcribir para procesar grabaciones nuevas con Whisper. Puede descargar el modelo.
- npm.cmd run buscar -- "cuatro imanes de neodimio" "portátil liviano seguro" --crear demo-pro --render genera un borrador de duración variable con la apertura y el cierre del Pro. Elegí un nombre nuevo cada vez. Usa frases de la transcripción, que pueden incluir palabras adicionales. Comprobá a oído los límites y revisá los encuadres antes de publicar.
- npm.cmd run reel -- demo-pro vuelve a exportar el borrador después de editarlo.

En reel.json cada plano indica archivo o fragmento único del nombre, inicio de origen, duración y zoom. Cada voz indica inicio en el montaje, archivo, inicio y fin de origen y texto. Cada título indica inicio, fin, altura en píxeles y texto. Usá segundos en décimas para las duraciones. La música opcional se indica con la clave musica y una ruta relativa al proyecto raíz.

Los MP4 y SRT se escriben en EXPORTACION. Los vídeos llevan el texto integrado. Los SRT son copias editables de los rótulos. No los superpongas de nuevo. Los controles técnicos quedan en PROYECTOS. El buscador no modifica el montaje ajustado a mano. Comparar.html reproduce las dos versiones finales si se mantiene junto a ellas. Los archivos anteriores del sistema están en CACHE/v1.
