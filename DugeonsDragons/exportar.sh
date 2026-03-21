#!/bin/bash

RUTA="/home/david/Documentos/git/Personal/Game_fast/DugeonsDragons"
SALIDA="/home/david/Documentos/git/Personal/Game_fast/contenido_proyecto.txt"

echo "📂 Leyendo desde: $RUTA"
echo "📝 Exportando a: $SALIDA"
echo "----------------------------------"

> "$SALIDA"

COUNT=0

while IFS= read -r archivo; do
    echo "########################################" >> "$SALIDA"
    echo "# ARCHIVO: $archivo" >> "$SALIDA"
    echo "########################################" >> "$SALIDA"
    echo "" >> "$SALIDA"
    cat "$archivo" >> "$SALIDA"
    echo -e "\n\n" >> "$SALIDA"
    COUNT=$((COUNT + 1))
done < <(find "$RUTA" -type f \( -name "*.py"  -name "*.md" -o -name "*.html" -o -name "*.css" -o -name "*.js" \))

echo "✅ Archivos exportados: $COUNT"
