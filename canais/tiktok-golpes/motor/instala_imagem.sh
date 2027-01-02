#!/bin/bash
# gerador de imagens gratuito em /opt/imagem (rodar instala_robo_voz.sh antes: usa o mesmo Python). ~7 GB. Erro 429 = site ocupado, rodar de novo
uv pip install -q --python /opt/vozqwen/bin/python "diffusers==0.35.2" "huggingface-hub<1.0"
mkdir -p /opt/imagem
cd /opt/imagem; H=https://huggingface.co; B=stabilityai/stable-diffusion-xl-base-1.0/resolve/main
g(){ mkdir -p $(dirname $1); [ -s $1 ] || { curl -sSL -f --retry 6 --retry-delay 20 -o $1.tmp $H/$2 && mv $1.tmp $1; }; }
for f in model_index.json scheduler/scheduler_config.json tokenizer/{merges.txt,vocab.json,special_tokens_map.json,tokenizer_config.json} tokenizer_2/{merges.txt,vocab.json,special_tokens_map.json,tokenizer_config.json} text_encoder/config.json text_encoder_2/config.json unet/config.json; do g base/$f $B/$f; done
g base/text_encoder/model.fp16.safetensors $B/text_encoder/model.fp16.safetensors & g base/text_encoder_2/model.fp16.safetensors $B/text_encoder_2/model.fp16.safetensors & g unet4.safetensors ByteDance/SDXL-Lightning/resolve/main/sdxl_lightning_4step_unet.safetensors & g base/vae/config.json madebyollin/sdxl-vae-fp16-fix/resolve/main/config.json; g base/vae/diffusion_pytorch_model.safetensors madebyollin/sdxl-vae-fp16-fix/resolve/main/diffusion_pytorch_model.safetensors; wait; echo BAIXOU
