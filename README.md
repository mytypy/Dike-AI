# 🚀 Как запустить проект

## 1. Подготовка

1. Заполнить все `.env` файлы  
2. Запустить сервер на RunPod:
   - GPU: **H100 SXM 80GB**
3. Указать образ:
vllm/vllm-openai:v0.14.1
---

## 2. Параметры дисков

| Тип диска       | Размер |
|-----------------|--------|
| Container Disk  | 10GB   |
| Volume Disk     | 80GB  |

- Volume mount path: /workspace

---

## 3. Команда запуска в Start Commands
```bash
--model Qwen/Qwen3-30B-A3B-Instruct-2507-FP8 --port 8000 --dtype bfloat16 --quantization fp8 --gpu-memory-utilization 0.98 --max-model-len 32768 --max-num-seqs 64 --api-key ВАШ_АПИ_КЛЮЧ
```

---
## 4. Переменные окружения (.env)
| Ключ       | Значение |
|-----------------|--------|
| HF_HOME  | /workspace/.cache/huggingface   |
| HF_TOKEN     | Ваш_HF_TOKEN  |
| LD_LIBRARY_PATH | /usr/local/nvidia/lib64:/usr/local/cuda/lib64 |
|PUBLIC_KEY | публичный_ssh_ключ |

## 5. Запустить проект
```bash
docker-compose up -d
```