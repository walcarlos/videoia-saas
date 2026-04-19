import subprocess
import os
import random
import requests
from openai import OpenAI

client = OpenAI(api_key="SUA_OPENAI_KEY")

def gerar_imagem(texto, path):
    try:
        response = client.images.generate(
            model="gpt-image-1",
            prompt=f"cinematic, ultra realistic: {texto}",
            size="1024x1792"
        )

        url = response.data[0].url
        img = requests.get(url).content

        with open(path, "wb") as f:
            f.write(img)

    except:
        with open("static/frame.png", "rb") as src:
            with open(path, "wb") as dst:
                dst.write(src.read())


def gerar_video(roteiro, output):

    frases = [f.strip() for f in roteiro.split(".") if f.strip()]

    os.makedirs("static/scenes", exist_ok=True)

    lista = "file_list.txt"

    with open(lista, "w") as f:

        for i, frase in enumerate(frases):

            img_path = f"static/scenes/img_{i}.png"

            gerar_imagem(frase, img_path)

            video_scene = f"static/scenes/scene_{i}.mp4"

            vf = "zoompan=z='min(zoom+0.0015,1.25)':d=125"

            cmd = [
                "ffmpeg",
                "-y",
                "-loop", "1",
                "-i", img_path,
                "-t", "4",
                "-vf", vf,
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                video_scene
            ]

            subprocess.run(cmd)

            f.write(f"file '{video_scene}'\n")

    temp = "static/scenes/temp.mp4"

    subprocess.run([
        "ffmpeg",
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", lista,
        "-c", "copy",
        temp
    ])

    subprocess.run([
        "ffmpeg",
        "-y",
        "-i", temp,
        "-c", "copy",
        output
    ])