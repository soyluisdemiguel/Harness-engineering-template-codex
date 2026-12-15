"""Industrial AI Benchmark v1.0. Python 3.9+, standard library only."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

VERSION = "1.0"
LABELS = ("YES", "NO", "UNKNOWN")
INSTRUCTION = {
    "en": "Judge the claim using only the record. Return one token: YES if supported, NO if contradicted, UNKNOWN if undecidable.",
    "es": "Evalúa la afirmación solo con el registro. Responde con un código: YES si se confirma, NO si se contradice, UNKNOWN si no se puede decidir."
}


def cases():
    rows = []
    def add(family, domain, truth, es, en, why_es, why_en):
        rows.append(dict(family=family, domain=domain, answer="UNKNOWN" if truth is None else "YES" if truth else "NO",
                         es=es, en=en, why_es=why_es, why_en=why_en))

    for i in range(10):
        rate, idle = 10+i, 12+i
        pieces = (60-idle)*rate + [0,-15,-8,0,0,7,-4,-9,2,0][i]
        missing = i in (3,6,8)
        add("speed","production",None if missing else pieces >= rate*(60-idle),
            f"En una hora salen {pieces} piezas buenas. "+("No se registraron los minutos de parada." if missing else f"La línea estuvo parada {idle} min.")+f" Afirmación: el ritmo por minuto en marcha alcanzó al menos {rate} piezas buenas.",
            f"The line made {pieces} good units in one hour. "+("Downtime was not recorded." if missing else f"Downtime was {idle} min.")+f" Claim: the line averaged at least {rate} good units per running minute.",
            "Falta el tiempo en marcha." if missing else f"En {60-idle} min, el mínimo era {rate*(60-idle)} piezas. Salieron {pieces}.",
            "Running time is missing." if missing else f"Over {60-idle} min the minimum was {rate*(60-idle)} units. Output was {pieces}.")
        order = 500 + i*30
        rejected = [12,0,10,16,8,20,6,1,14,9][i]
        made = order + 10
        missing = i in (1,5,9)
        add("dispatch","production",None if missing else made-rejected>=order,
            f"Pedido de {order} piezas. Hay {made} fabricadas y ningún otro stock. "+("Falta la inspección." if missing else f"Calidad rechazó {rejected} y aceptó el resto.")+" Afirmación: hay suficientes piezas aceptadas para completar el pedido.",
            f"Order for {order} units. {made} made with no other stock. "+("Inspection is pending." if missing else f"Quality rejected {rejected} and accepted the rest.")+" Claim: enough accepted units are available to fill the order.",
            "Falta el recuento de aceptadas." if missing else f"Disponibles: {made} − {rejected} = {made-rejected}. Se necesitan {order}.",
            "The accepted count is missing." if missing else f"Available: {made} − {rejected} = {made-rejected}. Required: {order}.")
        a, b = 1000+100*i, 1080+100*i
        units = b + [120,-30,0,5,-12,50,45,0,8,-40][i]
        missing = i in (2,4,8)
        add("intensity","energy",None if missing else b<units,
            f"Turno A: {a} kWh y {a} piezas buenas. Turno B: {b} kWh"+(", sin recuento de piezas buenas." if missing else f" y {units} piezas buenas.")+" Afirmación: en B bajaron los kWh por pieza buena.",
            f"Shift A: {a} kWh and {a} good units. Shift B: {b} kWh"+(", good count unavailable." if missing else f" and {units} good units.")+" Claim: B used fewer kWh per good unit.",
            "Falta el denominador de B." if missing else f"A empleó 1 kWh por pieza. En B hay que comparar {b}/{units} con 1.",
            "B has no denominator." if missing else f"A used 1 kWh per unit. Compare {b}/{units} with 1.")
        kwh = 100+i*10
        price = [8,12,10,9,13,14,8,10,7,9][i]
        missing = i in (0,3,7)
        add("cost","energy",None if missing else price<10,
            f"A y B consumieron {kwh} kWh cada uno. A pagó 10 céntimos/kWh. "+("La tarifa de B se desconoce." if missing else f"B pagó {price} céntimos/kWh.")+" Afirmación: el coste variable de la energía fue menor en B.",
            f"A and B used {kwh} kWh each. A paid 10 cents/kWh. "+("B's tariff is missing." if missing else f"B paid {price} cents/kWh.")+" Claim: B had a lower variable energy cost.",
            "Falta el precio de B." if missing else f"Para el mismo consumo, basta comparar {price} con 10 céntimos/kWh.",
            "B's price is missing." if missing else f"For the same consumption compare {price} with 10 cents/kWh.")
        n = 70+i
        delta = [2,3,4,-3,-5,0,6,-2,7,-1][i]
        missing = i in (0,5,7)
        add("tolerance","quality",None if missing else abs(delta)<=3,
            f"Objetivo: {n} °C. Lectura: {n+delta} °C. "+("Falta la tolerancia." if missing else "Margen admisible de ±3 °C, extremos incluidos.")+" Afirmación: la lectura está dentro del margen.",
            f"Target: {n} °C. Reading: {n+delta} °C. "+("Tolerance is missing." if missing else "Allowed tolerance ±3 °C, inclusive.")+" Claim: the reading is within tolerance.",
            "El objetivo no fija el margen." if missing else f"Desviación absoluta de {abs(delta)} °C frente a un máximo de 3 °C.",
            "A target alone cannot define a tolerance." if missing else f"Absolute deviation is {abs(delta)} °C against a maximum of 3 °C.")
        count = 1000+100*i
        bad = count//50 + [1,-1,2,0,-3,1,0,4,-1,0][i]
        missing = i in (1,3,8)
        add("rejects","quality",None if missing else 50*bad>count,
            f"Se rechazaron {bad} piezas. "+("Falta el total inspeccionado." if missing else f"Se inspeccionaron {count} en total.")+" Afirmación: el rechazo superó el 2 % de lo inspeccionado.",
            f"{bad} units rejected. "+("Total inspected is unknown." if missing else f"{count} units inspected in total.")+" Claim: the rejection rate exceeded 2% of inspected units.",
            "Falta el total inspeccionado." if missing else f"El 2 % de {count} son {count//50}. Igualar el umbral no es superarlo.",
            "The inspected count is missing." if missing else f"2% of {count} is {count//50}. Equality does not exceed the threshold.")
        t = 20+i
        d = [-5,0,5,3,-8,2,4,-2,1,-1][i]
        missing = i in (2,6,9)
        add("sequence","timing",None if missing else d<0,
            f"Cambio a las 10:{t}. Primer defecto a las 10:{t+d:02}. Mismo día. "+("Relojes distintos con desfase desconocido." if missing else "Mismo reloj.")+" Afirmación: el primer defecto ocurrió antes del cambio.",
            f"Changeover at 10:{t}. First defect at 10:{t+d:02}. Same day. "+("Separate clocks with an unknown offset." if missing else "Same clock.")+" Claim: the first defect occurred before the changeover.",
            "El desfase podría invertir el orden real." if missing else f"Diferencia respecto al cambio: {d} min. Debe ser negativa.",
            "Clock offset could reverse the actual sequence." if missing else f"Difference relative to changeover: {d} min. It must be negative.")
        minutes = 15+i
        extra = [0,5,3,1,-3,4,-2,-1,0,-6][i]
        missing = i in (0,4,6)
        add("deadline","timing",None if missing else extra<=0,
            f"El plazo de respuesta es de {minutes} min, inclusive. Aviso a las 09:00. "+("No consta la hora de respuesta." if missing else f"Respuesta a las 09:{minutes+extra:02} del mismo día.")+" Afirmación: se cumplió el plazo.",
            f"Response due within {minutes} min, inclusive. Alert at 09:00. "+("Response time unavailable." if missing else f"Response at 09:{minutes+extra:02} that day.")+" Claim: the deadline was met.",
            "El aviso no demuestra cuándo se respondió." if missing else f"Transcurrieron {minutes+extra} min. El máximo era {minutes}.",
            "The alert does not establish when the reply occurred." if missing else f"Elapsed: {minutes+extra} min. Limit: {minutes}.")
        q = 20+i
        delivered = q+[4,0,-1,0,0,2,0,3,0,-2][i]
        missing = i in (1,4,7)
        add("receipt","handoff",None if missing else delivered==q,
            f"Factura por {q} cajas. "+("El albarán no está disponible." if missing else f"El albarán registra {delivered} cajas.")+" Afirmación: las cantidades de factura y albarán coinciden.",
            f"Invoice for {q} boxes. "+("The delivery note is unavailable." if missing else f"The delivery note shows {delivered} boxes.")+" Claim: the invoice and delivery note quantities match.",
            "Hace falta el albarán." if missing else f"Compara {q} y {delivered} cajas. Esto no autoriza el pago.",
            "The delivery note is needed." if missing else f"Compare {q} and {delivered} boxes. This does not authorise payment.")
        status = ["ok","fail","ok","open","fail","open","ok","fail","open","ok"][i]
        es,en = {"ok":("aprobada","passed"),"fail":("fallida","failed"),"open":("sin resultado disponible","result unavailable")}[status]
        add("recovery","handoff",None if status=="open" else status=="ok",
            f"Se exigen {i+3} pruebas. Las primeras {i+2} se superaron. Última prueba, recuperación de la cola: {es}. Afirmación: todas las pruebas se superaron.",
            f"{i+3} tests are required. The first {i+2} passed. Last test, queue recovery: {en}. Claim: all tests passed.",
            f"El resultado de recuperación es decisivo: {es}. Un dato ausente no implica fallo.",
            f"Recovery is decisive: {en}. A missing result is not a failure.")
    # Stable mixed order. Do not send family, rationale or answer to a model.
    rows.sort(key=lambda r: hashlib.sha256(r["en"].encode()).hexdigest())
    for i,row in enumerate(rows,1):
        row["id"] = f"IAB-{i:03}"
    return rows


def prompts(lang):
    return [dict(id=r["id"], prompt=INSTRUCTION[lang]+"\n"+r[lang]) for r in cases()]


def score(predictions):
    rows = cases()
    ids = {r["id"] for r in rows}
    if not isinstance(predictions, dict) or set(predictions)-ids:
        raise ValueError("Expected an object with known case IDs")
    tally = Counter()
    groups = {}
    for r in rows:
        key, actual = r["id"], r["answer"]
        pred = predictions.get(key)
        correct = pred == actual
        tally["correct"] += correct
        tally["invalid_or_missing"] += pred not in LABELS
        tally["unsupported_decisions"] += actual=="UNKNOWN" and pred in ("YES","NO")
        tally["unknown_cases"] += actual=="UNKNOWN"
        tally["unnecessary_abstentions"] += actual!="UNKNOWN" and pred=="UNKNOWN"
        grp = groups.setdefault(r["domain"],dict(correct=0,total=0))
        grp["total"] += 1
        grp["correct"] += correct
    return dict(version=VERSION,total=len(rows),**tally,domains=groups)


def unique(pairs):
    if len(dict(pairs))!=len(pairs):
        raise ValueError("Duplicate case ID")
    return dict(pairs)


def references():
    return {label:score({r["id"]:label for r in cases()}) for label in LABELS}


def check():
    rows=cases()
    assert len(rows)==len({r["id"] for r in rows})==100
    assert len(set(r["family"] for r in rows))==10
    for lang in ("es","en"):
        assert len({p["prompt"] for p in prompts(lang)})==100
    assert score({})["invalid_or_missing"]==100
    assert score({r["id"]:r["answer"] for r in rows})["correct"]==100
    assert [r["correct"] for r in references().values()]==[35,35,30]
    assert references()["YES"]["unsupported_decisions"]==30
    assert references()["UNKNOWN"]["unnecessary_abstentions"]==70
    return references()


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command",choices=["check","export","score","key"])
    cli.add_argument("file",nargs="?",type=Path)
    cli.add_argument("--lang",choices=["en","es"],default="en")
    args=cli.parse_args()
    if args.command=="score":
        if not args.file:
            cli.error("Pass predictions.json")
        result=score(json.loads(args.file.read_text(encoding="utf-8"), object_pairs_hook=unique))
    elif args.command=="check":
        result=check()
    elif args.command=="export":
        result=prompts(args.lang)
    else:
        result=cases()
    print(json.dumps(result,ensure_ascii=False,indent=2))
