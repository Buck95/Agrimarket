# AgriMarket — MVP funcional
Requiere Python 3.10+; no requiere instalar paquetes. Abrir la carpeta en VS Code, terminal PowerShell: `py server.py`. Navegar a http://127.0.0.1:8000. No abrir index.html directamente. Detener con Ctrl+C. SQLite se crea automáticamente. No publicar este servidor de desarrollo en internet.

## Demostración
Publicar Aguacate, Frutas, Finca El Sol, 6000 COP, 20 kg. Buscar Aguacate, abrir ficha, solicitar 2 kg. Consultar solicitudes y comprobar total 12000 COP. Recargar y reiniciar servidor para verificar persistencia. Datos ficticios, sin pago, reserva ni autenticación. Las solicitudes son públicas dentro de la demo local. No ingresar datos personales.

## Git
`git init`, `git add .`, `git commit -m "Implementar MVP AgriMarket"`. Crear repositorio propio y seguir instrucciones de GitHub para subirlo. No se ha publicado ningún repositorio externo.

## Pruebas
`py test_api.py` inicia servidor temporal y verifica API y persistencia. Para Postman importar postman.json y ejecutar las peticiones con el servidor activo. Las pruebas humanas se registran en el informe, no se han realizado.
