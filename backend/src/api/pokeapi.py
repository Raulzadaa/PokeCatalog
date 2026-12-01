from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import JSONResponse
import requests
from typing import List

app = FastAPI()

# Function to perform a simple request to the PokéAPI
def get_pokemon_info(pokemon_name):
    try:
        # Make a GET request to the PokéAPI
        response = requests.get(f"https://pokeapi.co/api/v2/pokemon/{pokemon_name}")
        response.raise_for_status()  # Raise an error for bad responses

        # Parse the JSON response
        pokemon_info = response.json()

        # Return the Pokemon information as JSON
        return JSONResponse(content=pokemon_info)

    except requests.exceptions.HTTPError as http_err:
        return JSONResponse(content={"error": f"HTTP error occurred: {http_err}", "status_code": 400})
    except requests.exceptions.RequestException as err:
        return JSONResponse(content={"error": f"An error occurred: {err}", "status_code": 500})


# Function to get the locations of a Pokémon in a specific game
def get_pokemon_locations_info(pokemon_name, game_name):
    try:
        # Make a GET request to the PokéAPI to get the pokemon's locations
        response = requests.get(f'https://pokeapi.co/api/v2/pokemon/{pokemon_name}')
        response.raise_for_status()

        # Parse the JSON response
        pokemon_info = response.json()

        response = requests.get(pokemon_info['locatiopn_area_encounters'])
        response.raise_for_status()

        locations_info = response.json()

        # Filter locations based on the game
        locations = [location for location in pokemon_info[''] if location['game_name'] == game_name]

        # Return the list of locations as JSON
        return JSONResponse(content=locations)

    except requests.exceptions.HTTPError as http_err:
        return JSONResponse(content={'error': f'HTTP error occurred: {http_err}', 'status_code': 400})
    except requests.exceptions.RequestException as err:
        return JSONResponse(content={'error': f'An error occurred: {err}', 'status_code': 500})


# Route to handle requests for Pokemon information
@app.get("/pokemon/{pokemon_name}")
async def get_pokemon(pokemon_name: str):
    return get_pokemon_info(pokemon_name)

# Route to handle requests for Pokémon locations
@app.get("/pokemon/{pokemon_name}/locations")
async def get_pokemon_locations(pokemon_name: str, game_name: str):
    return get_pokemon_locations_info(pokemon_name, game_name)

# Run the FastAPI application
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

