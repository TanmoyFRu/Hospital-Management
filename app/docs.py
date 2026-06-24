import tornado.web

class DocsHandler(tornado.web.RequestHandler):
    def get(self):
        html_content = """<!DOCTYPE html>
<html>
  <head>
    <title>Hospital API Reference</title>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
  </head>
  <body>
    <script id="api-reference" data-url="/openapi.json"></script>
    <script src="https://cdn.jsdelivr.net/npm/@scalar/api-reference"></script>
  </body>
</html>"""
        self.write(html_content)
