# Som — ambiente contínuo + impactos nos cortes

**Por que esta referência está aqui:** o vídeo diz que o som é metade do filme e que a precisão é a mesma da imagem: tudo em segundos e em números.

## Números e regras do método

- **Ambiente contínuo** de mar/vento em estéreo, sem cortes audíveis entre planos.
- **Impacto em cada corte**: nos cortes de bloco (ex.: 4 s, 10 s, 18 s) entrar whoosh + hit (BRAAAM / sub), com ataque no mesmo quadro do corte.
- **Dinâmica real**: `LRA ~5–8 LU`, sem compressão dupla.
- **Narração**: dizer em que segundo a fala começa, quanto dura e onde há respiração (ex.: "pausa de meio segundo antes da última palavra").
- **Voz**: Algenib (Gemini) no canal; qualquer voz deve ser declarada se for sintética.

## Mapa de som da cena01 (30 s)

| Tempo | Som |
|---|---|
| 0–4 s | mar calmo, vento leve, silêncio de tensão |
| 4–10 s | sub grave crescendo com a criatura; água escorrendo |
| 10–13,5 s | impacto + cortina de água caindo (whoosh longo) |
| 18 s (corte) | hit seco + silêncio curto de 0,3 s antes do olho abrir |
| 21–26 s | batimento cardíaco baixo enquanto o olho procura |
| 26–30 s | respiração grave da criatura + ping quando encontra a balsa |

## Como adicionar uma referência de som

```
ffmpeg -i referencias-videos/ref01.ogv -vn -ac 2 -ar 48000 banco-referencias/som/ref01-ambiente.wav
```
E escrever ao lado um `.md` explicando **por que** aquela referência está no banco.
