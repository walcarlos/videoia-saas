import sqlite3
import time
import threading

from engine.ai import gerar_roteiro
from engine.video import gerar_video

def worker():
    while True:
        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        c.execute("SELECT * FROM jobs WHERE status='pending' LIMIT 1")
        job = c.fetchone()

        if job:
            job_id, user, prompt = job[0], job[1], job[2]

            c.execute("UPDATE jobs SET status='processing' WHERE id=?", (job_id,))
            conn.commit()

            try:
                roteiro = gerar_roteiro(prompt)

                filename = f"video_{job_id}.mp4"
                output = f"static/videos/{filename}"

                gerar_video(roteiro, output)

                c.execute("UPDATE jobs SET status='done', file=? WHERE id=?", (filename, job_id))

            except:
                c.execute("UPDATE jobs SET status='error' WHERE id=?", (job_id,))

            conn.commit()

        conn.close()
        time.sleep(2)

def iniciar_worker():
    thread = threading.Thread(target=worker, daemon=True)
    thread.start()