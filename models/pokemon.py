import requests  # Biblioteca para realizar peticiones HTTP a APIs externas
import base64  # Biblioteca para codificar/decodificar contenido en base64 (útil para campos Image en Odoo)
from odoo import models, fields, api  # Importes de Odoo: definición de modelos, campos y utilidades de API
from odoo.exceptions import UserError  # Excepción de Odoo para mostrar errores al usuario

class PokemonData(models.Model):
    # Nombre técnico del modelo en Odoo (table/modelo en DB)
    _name = 'poke.connector'
    # Descripción legible del modelo
    _description = 'Datos de Pokémon'
    # Campo que se usará como nombre representativo (rec_name)
    _rec_name = 'name'

    # Definición de campos del modelo:
    name = fields.Char(string='Nombre del Pokémon', required=True)
    # poke_id guarda el identificador del Pokémon en la PokeAPI (ID en la Pokédex)
    poke_id = fields.Integer(string='ID Pokedex', readonly=True)
    # height y weight son atributos que vienen de la API y se marcan como readonly
    height = fields.Integer(string='Altura', readonly=True)
    weight = fields.Integer(string='Peso', readonly=True)
    # Campo para guardar la imagen codificada en base64. Odoo usa image_1920 para imagenes grandes.
    image_1920 = fields.Image(string="Imagen", max_width=1920, max_height=1920) 

    def action_get_pokemon(self):
        """Conecta con la API y actualiza los campos.

        Método pensado para ejecutarse manualmente (por ejemplo desde un botón).
        Para cada registro en self:
         - consulta la PokeAPI por el nombre del Pokémon,
         - obtiene datos como id, height, weight,
         - descarga la imagen oficial (artwork) y la guarda en image_1920,
         - actualiza el nombre con el nombre oficial formateado.
        """
        # Iteramos sobre los registros por si el método se ejecuta con varios seleccionados
        for record in self:
            # Si no hay nombre en el registro, pasamos al siguiente
            if not record.name:
                continue
            
            # Preparamos la URL de la API. Se normaliza el nombre: minúsculas y sin espacios alrededor.
            # Ej: 'Pikachu' -> 'pikachu' y se consulta: https://pokeapi.co/api/v2/pokemon/pikachu
            api_url = f'https://pokeapi.co/api/v2/pokemon/{record.name.lower().strip()}'
            
            try:
                # 1. Petición HTTP a la API pública de Pokémon
                response = requests.get(api_url)
                
                # 2. Comprobamos que la respuesta sea 200 OK antes de procesar JSON
                if response.status_code == 200:
                    data = response.json()  # Contenido JSON de la respuesta convertido a dict
                    
                    # 3. Navegamos en la estructura de datos para obtener la URL del artwork oficial
                    #    La ruta usada es: sprites -> other -> official-artwork -> front_default
                    image_url = data['sprites']['other']['official-artwork']['front_default']
                    image_content = False  # Valor por defecto si no hay imagen disponible
                    
                    # 4. Si hay URL de imagen, realizamos otra petición para descargarla
                    if image_url:
                        img_response = requests.get(image_url)
                        # Si la descarga fue correcta, codificamos el contenido en base64
                        if img_response.status_code == 200:
                            # base64.b64encode devuelve bytes; Odoo acepta bytes o str base64 para campos Image
                            image_content = base64.b64encode(img_response.content)

                    # 5. Escribimos/actualizamos los campos en el registro Odoo usando record.write
                    #    - poke_id: id numérico desde la API
                    #    - height: altura desde la API
                    #    - weight: peso desde la API
                    #    - image_1920: contenido de la imagen en base64 (o False si no existe)
                    #    - name: se guarda el nombre oficial con capitalización (ej: 'pikachu' -> 'Pikachu')
                    record.write({
                        'poke_id': data['id'],
                        'height': data['height'],
                        'weight': data['weight'],
                        'image_1920': image_content,
                        'name': data['name'].capitalize() # Guardar nombre oficial formateado
                    })
                else:
                    # Si la API devuelve un código distinto a 200 se lanza un UserError para informar al usuario
                    # Ejemplo: 404 Not Found -> Pokémon no existente
                    raise UserError(f"No se encontró el Pokémon: {record.name}")
                    
            except requests.exceptions.RequestException as e:
                # Capturamos errores de red / conexión y los mostramos al usuario Odoo
                raise UserError(f"Error de conexión: {e}")
