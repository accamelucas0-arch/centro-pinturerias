---
name: investigar-producto
description: Investiga si un producto conviene para vender o hacer dropshipping en Argentina. Usar cuando se pida investigar Mercado Libre, cuánto se vende algo, quién lo vende y cómo lo comunica, competencia, proveedores (Dropi, Unidrop, Dropdeal, Caufy), producto ganador o margen. Da un veredicto con evidencia antes de armar marca, tienda o anuncios.
---

# Investigar un producto

Objetivo: decidir **sí, no o falta un dato** antes de gastar tiempo en marca, tienda o anuncios.

## Reglas

- Buscar primero las razones para descartarlo. Un producto pasa por evidencia, no por entusiasmo.
- Cada número lleva fuente, fecha de consulta y tipo: **visto** en la página, **resultado de búsqueda** o **estimado**.
- "Más vendido" es una etiqueta, no una cantidad. "+100 vendidos" es un piso acumulado, no ventas del mes.
- No sumar plataformas para inventar un total. Si no hay dato, escribir "sin dato".
- No confundir costo del proveedor con precio de venta. Si la fuente no aclara, es "sin dato".
- Si un sitio bloquea la lectura, no esquivarlo: usar otra fuente o pedir una captura.

## Pasos

### 1. Demanda
En Mercado Libre, buscar el producto con 3 nombres distintos y también en pack (x2, x3, combo). Anotar hasta 10 publicaciones comparables: título, precio, vendidos visibles, opiniones, vendedor y enlace.
Sumar Dropi (Dropdata muestra un ranking estimado por movimiento de stock) y Google Trends si se puede abrir.

### 2. Precio y competencia
Buscar siempre **la alternativa más barata comparable**: mismo uso, tamaño y cantidad de unidades. Anotar también packs, importados y mayoristas que venden al público.

### 3. Quién vende y cómo lo comunica
De 3 a 5 vendedores: promesa principal, precio y oferta, fotos o video, garantía, medios de pago, quejas repetidas en las opiniones. Para anuncios activos, Biblioteca de Anuncios de Meta. Terminar con el hueco que nadie cubre, o decir que no hay.

### 4. Proveedor
Costo por unidad, flete, stock, composición, fotos y videos con permiso de uso, quién paga las devoluciones. El costo de Dropi se ve dentro de la cuenta: pedir una captura.

### 5. Cuenta y filtros
Correr el script con los datos juntados. Omitir los que no se tengan: el script los marca como faltantes.

```bash
python3 .claude/skills/investigar-producto/scripts/evaluar.py \
  --precio 33900 --costo 13500 --flete 6000 --comision 5 --impuestos 3.5 \
  --competidor 6500 --vendidos 100 50 5 --fotos no
```

Filtros: 1.000 vendidos visibles en al menos 2 publicaciones, $10.000 de margen por venta, ningún comparable a mitad de precio o menos, y fotos reales del proveedor. Son criterios propios, se pueden cambiar con parámetros.

### 6. Riesgos
Descartar o advertir: promesas de salud, cosmética o alimentos sin habilitación, marcas falsificadas, electricidad sin certificación, talles, piezas frágiles.

## Fuentes de datos

| Fuente | Para qué | Límite |
|---|---|---|
| WebSearch con `allowed_domains: ["mercadolibre.com.ar"]` | Precios y vendidos | Puede estar desactualizado |
| Páginas de listados de Mercado Libre | Verificar publicaciones | Probado el 23/12/2026: 403 desde la nube |
| API oficial de Mercado Libre | Categoría de un producto (`/sites/MLA/domain_discovery/search?q=`), sin clave | Probado el 23/12/2026 sin token: la búsqueda, el catálogo y las tendencias dan 403. Los más vendidos (`/highlights`) piden token, que dura 6 horas; hay reportes de que también se bloquea |
| Apify, `topapi/mercadolibre-scraper` | Precio, vendidos y vendedor por publicación | Pide cuenta y token. USD 0,00045 por publicación el 23/12/2026; plan gratis de USD 5 por mes. Sin probar. Poner un límite de resultados |
| Captura del usuario | Costos de Dropi, vendidos | La más confiable para costos |

Las claves nunca van en el repositorio ni en el chat.

## Entrega

1. Veredicto en una oración.
2. Tabla de evidencia: dato, valor, fuente, fecha y tipo.
3. Qué lo haría fracasar.
4. Los datos que faltan y cómo conseguirlos.

Comparar al menos 3 productos cuando se pida "el mejor". Si ninguno pasa, decirlo.
