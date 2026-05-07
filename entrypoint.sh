#!/bin/sh
# Запускаем v2rayA в фоне
v2raya --address 0.0.0.0:2017 &
V2RAYA_PID=$!

# Ждём пока она сгенерирует конфиг
echo "Waiting for config generation..."
for i in $(seq 1 30); do
    if [ -f /etc/v2raya/config.json ]; then
        sleep 2  # дать время дописать файл полностью
        break
    fi
    sleep 1
done

# Патчим 127.0.0.1 → 0.0.0.0 в inbounds
sed -i 's/"listen":"127.0.0.1"/"listen":"0.0.0.0"/g' /etc/v2raya/config.json
echo "Patched listen addresses:"
grep -o '"listen":"[^"]*"' /etc/v2raya/config.json

# Убиваем xray (его перезапустит v2rayA или перезапускаем сами)
pkill xray || true
sleep 1
# Запускаем xray с пропатченным конфигом
/usr/local/bin/xray run --config=/etc/v2raya/config.json &

# Держим контейнер живым через v2rayA
wait $V2RAYA_PID