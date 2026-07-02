# Prompt reutilizable: construir un perfil de búsqueda laboral con Claude

Claude no tiene información previa sobre vos más allá de lo que le pases en
la conversación (CV, mensajes, archivos adjuntos). Este prompt sirve para
arrancar ese proceso desde cero en cualquier chat nuevo, generando un
perfil estructurado que después se puede usar como input de un sistema de
matching de ofertas (como `config/profile.yaml` en este proyecto).

## Cómo usarlo

1. Abrí un chat nuevo con Claude.
2. Adjuntá tu CV actualizado.
3. Pegá el siguiente prompt.

## Prompt

```
Actuá como un asesor de carrera especializado en el mercado laboral
argentino. Te voy a pasar mi CV adjunto.

Con base en el CV, preguntame lo que haga falta sobre:
1. Pretensión salarial (o si preferís no filtrar por salario).
2. Disponibilidad horaria (full-time, part-time, freelance, o si tenés
   otros compromisos laborales en paralelo).
3. Zona geográfica y modalidad de trabajo preferida (presencial, híbrido,
   remoto, y si considerás oportunidades remotas internacionales).
4. Áreas o especializaciones que querés priorizar, y cuáles preferís
   evitar.
5. Nivel de seniority que estás buscando (junior, semi-senior, senior,
   jefatura/coordinación).
6. Objetivos de carrera de mediano plazo (¿buscás un cambio de rubro,
   crecimiento vertical, algo compatible con otro proyecto propio, etc.?).

Con mis respuestas, armá un perfil de búsqueda laboral estructurado en
formato YAML, con estas secciones: keywords_incluir, keywords_excluir,
ubicaciones, modalidades_valoradas, seniority_prioridad, idiomas_valorados.

Después, explicame en 3-4 líneas qué tipo de ofertas debería priorizar un
sistema de matching automático usando ese perfil.
```

## Por qué conviene este formato

- Separa el **perfil** (datos personales/preferencias) del **código** que
  lo usa, así podés reutilizar el mismo prompt en otro proyecto o pedirle a
  Claude que actualice el perfil sin tocar los scrapers.
- El formato YAML es fácil de leer y editar a mano después, sin depender de
  volver a correr el prompt cada vez que cambia una preferencia menor.
