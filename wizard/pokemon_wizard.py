import requests
import base64
from odoo import models, fields

from odoo.exceptions import UserError

class PokemonWizard(models.TransientModel):
    _name = 'pokedex.pokemon.wizard'
    _description = 'Wizard para buscar Pokémon'

    pokemon_name = fields.Char(string='Nombre o ID del Pokémon', required=True)

    def action_search_pokemon(self):
        """Busca el pokémon y devuelve la acción del reporte."""
        self.ensure_one()

        api_url = f'https://pokeapi.co/api/v2/pokemon/{self.pokemon_name.lower().strip()}'

        try:
            response = requests.get(api_url)

            if response.status_code == 200:
                data = response.json()

                image_url = data['sprites']['other']['official-artwork']['front_default']
                image_content = False

                if image_url:
                    img_response = requests.get(image_url)
                    if img_response.status_code == 200:
                        image_content = base64.b64encode(img_response.content)

                # Crear un nuevo registro en poke.connector con los datos
                pokemon_record = self.env['poke.connector'].create({
                    'name': data['name'].capitalize(),
                    'poke_id': data['id'],
                    'height': data['height'],
                    'weight': data['weight'],
                    'image_1920': image_content,
                })

                # Devolver la acción del reporte para el registro recién creado
                return self.env.ref('pokedex.action_report_pokemon').report_action(pokemon_record)

            else:
                raise UserError(f"No se encontró el Pokémon: {self.pokemon_name}")

        except requests.exceptions.RequestException as e:
            raise UserError(f"Error de conexión: {e}")
