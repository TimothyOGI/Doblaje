#!/usr/bin/env python3
"""Revisa un paquete de proyecto antes de entregarlo.  Uso: python3 herramientas/validar_paquete.py CARPETA"""
import json, os, sys

def main(carpeta):
    errores, avisos = [], []
    ruta = os.path.join(carpeta, 'proyecto.json')
    if not os.path.isfile(ruta):
        sys.exit('FALTA proyecto.json en ' + carpeta)
    p = json.load(open(ruta, encoding='utf-8'))
    partes = p.get('partes') or []
    if not partes: errores.append('no hay partes')
    declarados = {x.get('id') for x in p.get('personajes', [])}
    ids = set()
    for i, n in enumerate(partes, 1):
        donde = 'parte %d (%s)' % (i, n.get('titulo', '?'))
        if not n.get('voz'): errores.append(donde + ': falta "voz"')
        for clave in ('voz', 'musica', 'video'):
            f = n.get(clave)
            if f and not os.path.isfile(os.path.join(carpeta, f)): errores.append('%s: no existe el archivo %s' % (donde, f))
        for f, _ in n.get('cues', []):
            if not os.path.isfile(os.path.join(carpeta, f)): errores.append('%s: no existe la imagen %s' % (donde, f))
        if not n.get('musica'): avisos.append(donde + ': sin "musica"; si la música va dentro de "voz", se apagará junto con el personaje')
        antes = -1
        for k, l in enumerate(n.get('lineas', []), 1):
            lid = str(l.get('id') or '%d.%02d' % (i, k)); aqui = '%s línea %s' % (donde, lid)
            if lid in ids: errores.append(aqui + ': id repetido')
            ids.add(lid)
            if any(c in lid for c in '\\/:*?"<>|'): errores.append(aqui + ': el id no puede llevar \\ / : * ? " < > |')
            v = str(l.get('voz', ''))
            if not v or not all(c.isalnum() or c == '-' for c in v) or not v.isascii(): errores.append(aqui + ': "voz" debe ser un id simple (A-Z, 0-9, guion)')
            elif declarados and v not in declarados: avisos.append(aqui + ': el personaje %s no está en "personajes"' % v)
            t0, t1 = l.get('t0'), l.get('t1')
            if not isinstance(t0, (int, float)) or not isinstance(t1, (int, float)) or t1 <= t0: errores.append(aqui + ': t0/t1 inválidos'); continue
            if t0 < antes - 0.01: avisos.append(aqui + ': empieza antes de que termine la anterior (se traslapan)')
            elif t0 - antes < 0.25 and antes >= 0: avisos.append(aqui + ': menos de 0.25 s de aire con la anterior')
            antes = t1
            ws = l.get('ws')
            if ws:
                if any(not (t0 - 0.3 <= w[1] <= t1 + 0.3) for w in ws): avisos.append(aqui + ': hay palabras con tiempo fuera de la línea')
                if any(ws[j][1] < ws[j-1][1] for j in range(1, len(ws))): errores.append(aqui + ': los tiempos de las palabras no van en orden')
            elif not l.get('texto'): errores.append(aqui + ': falta "ws" o "texto"')
    for a in avisos: print('AVISO  ' + a)
    for e in errores: print('ERROR  ' + e)
    print('%d partes, %d líneas, %d errores, %d avisos' % (len(partes), len(ids), len(errores), len(avisos)))
    sys.exit(1 if errores else 0)

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
