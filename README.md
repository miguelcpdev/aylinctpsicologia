# aylinctpsicologia

Web estática de [aylinctpsicologia.com](https://aylinctpsicologia.com). Sin dependencias.

```bash
python3 build.py --serve   # genera public/ y la sirve en http://localhost:8010
```

- Textos, precios y datos de contacto: `src/content.py`
- Textos legales: `src/legal/`
- Landing `/terapia-online/` (sin enlace en el menú): textos al final de `src/content.py`
- Estilos, scripts, imágenes y fuentes: `src/assets/`
- Publicar en Cloudflare: subir la carpeta `public/` (configuración en `wrangler.jsonc`)

## Pendiente de confirmar con Aylin

- Precio de la primera visita (hoy 65 €, igual que la tarifa estándar, con la etiqueta "Precio reducido")
- Número de colegiada para el aviso legal
- Grafía del apellido (Cavusoglu / Cavusolglu) y correo de los textos legales
- Si atiende en persona, y dónde
- Que el buzón `info@aylinctpsicologia.com` recibe correo
- Revisión de la política de privacidad (datos de salud)
