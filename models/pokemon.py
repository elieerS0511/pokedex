import requests
import base64
from odoo import models, fields, api
from odoo.exceptions import UserError

class PokemonData(models.Model):
    _name = 'poke.connector'
    _description = 'Datos de Pokémon'
    _rec_name = 'name'

    name = fields.Char(string='Nombre del Pokémon', required=True)
    poke_id = fields.Integer(string='ID Pokedex', readonly=True)
    height = fields.Integer(string='Altura', readonly=True)
    weight = fields.Integer(string='Peso', readonly=True)
    # Campo para guardar la imagen
    image_1920 = fields.Image(string="Imagen", max_width=1920, max_height=1920) 

    def action_get_pokemon(self):
        """Conecta con la API y actualiza los campos"""
        for record in self:
            if not record.name:
                continue
            
            # Limpiamos el nombre para la URL (ej: Pikachu -> pikachu)
            api_url = f'https://pokeapi.co/api/v2/pokemon/{record.name.lower().strip()}'
            
            try:
                # 1. Petición a la API
                response = requests.get(api_url)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # 2. Obtener URL de la imagen (sprite frontal)
                    image_url = data['sprites']['other']['official-artwork']['front_default']
                    image_content = False
                    
                    # 3. Descargar la imagen si existe
                    if image_url:
                        img_response = requests.get(image_url)
                        if img_response.status_code == 200:
                            image_content = base64.b64encode(img_response.content)

                    # 4. Escribir valores en la base de datos
                    record.write({
                        'poke_id': data['id'],
                        'height': data['height'],
                        'weight': data['weight'],
                        'image_1920': image_content,
                        'name': data['name'].capitalize() # Guardar nombre oficial formateado
                    })
                else:
                    raise UserError(f"No se encontró el Pokémon: {record.name}")
                    
            except requests.exceptions.RequestException as e:
                raise UserError(f"Error de conexión: {e}")
