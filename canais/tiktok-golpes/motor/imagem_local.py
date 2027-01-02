"""gera imagem realista sem fal (SDXL + Lightning 4 passos, licença openrail++, uso comercial permitido). CPU.
uso: /opt/vozqwen/bin/python motor/imagem_local.py SAIDA.png "descrição em inglês" [semente] [largura altura]"""
import sys,gc,time,torch,warnings;warnings.filterwarnings('ignore')
from diffusers import StableDiffusionXLPipeline as P,UNet2DConditionModel as U,EulerDiscreteScheduler as S
from safetensors.torch import load_file
out,tx=sys.argv[1:3];sm=int(sys.argv[3]) if len(sys.argv)>3 else 1;w,h=map(int,sys.argv[4:6]) if len(sys.argv)>5 else (768,1344)
B='/opt/imagem/base';t0=time.time();torch.set_num_threads(4);d=torch.bfloat16
p=P.from_pretrained(B,unet=None,vae=None,variant='fp16',torch_dtype=torch.float32)
with torch.no_grad():e,_,pe,_=p.encode_prompt(tx,device='cpu',num_images_per_prompt=1,do_classifier_free_guidance=False)
del p;gc.collect();print('texto %.0fs'%(time.time()-t0),flush=True)
with torch.device('meta'):u=U.from_config(U.load_config(B,subfolder='unet'))
u.load_state_dict({k:v.to(d) for k,v in load_file('/opt/imagem/unet4.safetensors').items()},assign=True);u.eval()
p=P.from_pretrained(B,unet=u,text_encoder=None,text_encoder_2=None,tokenizer=None,tokenizer_2=None,vae=None,torch_dtype=d)
p.scheduler=S.from_config(p.scheduler.config,timestep_spacing='trailing');p.vae_scale_factor=8
g=torch.Generator().manual_seed(sm)
l=p(prompt_embeds=e.to(d),pooled_prompt_embeds=pe.to(d),num_inference_steps=4,guidance_scale=0,width=w,height=h,generator=g,output_type='latent',callback_on_step_end=lambda *a:(print('passo',a[1],'%.0fs'%(time.time()-t0),flush=True),a[3])[1]).images
del p,u;gc.collect()
from diffusers import AutoencoderKL as A
from diffusers.image_processor import VaeImageProcessor as I
v=A.from_pretrained(B,subfolder='vae',torch_dtype=torch.float32);v.enable_tiling()
with torch.no_grad():x=v.decode(l.float()/v.config.scaling_factor).sample
I(vae_scale_factor=8).postprocess(x)[0].save(out);print('fechou %s %.0fs'%(out,time.time()-t0))
