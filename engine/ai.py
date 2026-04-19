from openai import OpenAI

client = OpenAI(api_key="SUA_OPENAI_KEY")

def gerar_roteiro(prompt):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "Crie roteiros curtos, cinematográficos e virais para vídeos curtos."
            },
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content