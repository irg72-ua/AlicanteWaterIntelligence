# Configurar Google Sheets para recibir datos del juego AWI

## Paso 1: Crear la hoja de cálculo

1. Ve a [Google Sheets](https://sheets.google.com) y crea una hoja nueva
2. Ponle de nombre: **AWI - Respuestas**
3. En la fila 1, pon estas cabeceras (una por columna):

```
timestamp | nombre | barrio | eco_score | perfil | puntos | racha_max | litros_dia | ahorro_potencial | n_hab | tipo | jardin | piscina | ducha_dur | duchas_dia | lav_freq | lavav | fregar | ac | fuga_reac | fugas_aw | grifo_dientes | plantas | riego | mascotas | deporte | motiv | datos_completos
```

## Paso 2: Crear el script de Google Apps Script

1. Desde la hoja, ve a **Extensiones > Apps Script**
2. Borra todo el código que haya y pega esto:

```javascript
function doPost(e) {
  var sheet = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
  var data = JSON.parse(e.postData.contents);
  var vars = data.variables || {};
  
  sheet.appendRow([
    data.timestamp || '',
    data.nombre || '',
    data.barrio || '',
    data.eco_score || '',
    data.perfil || '',
    data.puntos || '',
    data.racha_max || '',
    data.litros_dia || '',
    data.ahorro_potencial_dia || '',
    vars.n_hab || '',
    vars.tipo || '',
    vars.jardin === true ? 'Sí' : vars.jardin === false ? 'No' : (vars.jardin || ''),
    vars.piscina || '',
    vars.ducha_dur || '',
    vars.duchas_dia || '',
    vars.lav_freq || '',
    vars.lavav === true ? 'Sí' : vars.lavav === false ? 'No' : (vars.lavav || ''),
    vars.fregar || '',
    vars.ac || '',
    vars.fuga_reac || '',
    vars.fugas_aw || '',
    vars.grifo_dientes || '',
    vars.plantas || '',
    vars.riego || '',
    vars.mascotas || '',
    vars.deporte || '',
    vars.motiv || '',
    JSON.stringify(data)
  ]);
  
  return ContentService
    .createTextOutput(JSON.stringify({ok: true, row: sheet.getLastRow()}))
    .setMimeType(ContentService.MimeType.JSON);
}
```

3. Guarda el proyecto (Ctrl+S)
4. Haz clic en **Implementar > Nueva implementación**
5. Tipo: **Aplicación web**
6. Ejecutar como: **Yo**
7. Quién tiene acceso: **Cualquier persona**
8. Haz clic en **Implementar**
9. **COPIA LA URL** que te da (será algo como `https://script.google.com/macros/s/XXXXX/exec`)

## Paso 3: Pegar la URL en el juego

1. Abre `juego_awi.html`
2. Busca la línea que dice `GOOGLE_SHEETS_URL`
3. Pega tu URL ahí

## Paso 4: Subir a GitHub Pages

```bash
cd MareNostrum
git add juego/juego_awi.html
git commit -m "Add AWI game"
git push
```

Luego en GitHub > Settings > Pages > Source: main > /root > Save

El juego estará en: `https://fte4-ua.github.io/MareNostrum/juego/juego_awi.html`
