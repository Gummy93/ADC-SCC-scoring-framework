### Import packages & Prepare environment ###
import pandas as pd
import os

path = './'

# Hugging Face cache and offline mode are configured
# in the SLURM submission script.
# No Hugging Face API token is required for offline inference.


### Load the Prov-GigaPath model (tile and slide encoder models) ###
from gigapath.pipeline import load_tile_slide_encoder

# Load the tile and slide encoder models
# NOTE: The CLS token is not trained during the slide-level pretraining.
# Here, we enable the use of global pooling for the output embeddings.
tile_encoder, slide_encoder_model = load_tile_slide_encoder(global_pool=True)


### For TCGA-LUAD/LUSC samples ###
tile_all = pd.read_csv(path + 'tile_all_rmN.csv', sep='\t')


### Prepare output directories ###
os.makedirs(path + 'Tile_df/', exist_ok=True)
os.makedirs(path + 'Slide_df/', exist_ok=True)


### Run slide-level inference ###
import torch
from gigapath.pipeline import run_inference_with_slide_encoder

sample_L = list(set(tile_all['Sample']))
print("Number of samples:", len(sample_L))

for i in sample_L:
    print(i)
    tile_sdf = tile_all[tile_all['Sample'].isin([i])].reset_index(drop=True)
    tile_sdf.to_csv(path + 'Tile_df/' + i.split('.')[0] + '_tile.csv', sep='\t')

    # Convert to PyTorch tensor format
    coords_split = tile_sdf['Coordinate'].str.split('x-', n=1, expand=True)
    x_vals = coords_split[0].astype(float)
    y_vals = coords_split[1].str.replace('y', '', regex=False).astype(float)
    coords = pd.concat([x_vals, y_vals], axis=1)
    embeddings = tile_sdf.iloc[:, 2:].astype(float)
    tile_embeds = torch.tensor(embeddings.values, dtype=torch.float32)
    coords_tensor = torch.tensor(coords.values, dtype=torch.float32)
    tile_encoder_outputs = {
        'tile_embeds': tile_embeds,
        'coords': coords_tensor
    }
    print(len(tile_encoder_outputs['tile_embeds']),
          len(tile_encoder_outputs['coords']))

    # Run inference with the slide encoder
    slide_embeds = run_inference_with_slide_encoder(
        slide_encoder_model=slide_encoder_model,
        **tile_encoder_outputs
    )

    new_slide_embeds = slide_embeds.copy()

    for j in new_slide_embeds.keys():
        new_slide_embeds[j] = new_slide_embeds[j][0].numpy().tolist()

    sample_14embeds_df = pd.DataFrame(new_slide_embeds)
    sample_14embeds_df.to_csv(
        path + 'Slide_df/' + i.split('.')[0] + '_slide.csv',
        sep='\t'
    )
    
    
