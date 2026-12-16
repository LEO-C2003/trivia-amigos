import random
import threading
import streamlit as st

PREGUNTAS = [
    ("Quien es el mas guapo entre Cristian, Marcos, Carlos, DROO Y lEONCIO NSUE?", "LEONCIO NSUE"),
    ("Como se llama la novia de Ebang Ntutumu?", "CRISTEL"),
    ("Como se llama la novia de Leoncio NSUE?", "CRISTINA"),
    ("Como se llama la novia de Marcos Nguema?", "CELINA"),
    ("como se llama el negocio de CRISTEL", "ELIC BUQUETE"),
    ("Como se llama el negocio de CRISTINA", "KEYSOMA"),
    ("Quien es el feo entre Cristian, Marcos, Carlos, DROO Y lEO", "MARCOS"),
]

# Memoria compartida por todos los que abren la app
@st.cache_resource
def obtener_marcador():
    return {"lock": threading.Lock(), "resultados": []}

marcador = obtener_marcador()

def iniciar_partida():
    st.session_state.orden = random.sample(PREGUNTAS, len(PREGUNTAS))
    st.session_state.indice = 0
    st.session_state.puntos = 0
    st.session_state.mensaje = ""
    st.session_state.guardado = False

if "orden" not in st.session_state:
    iniciar_partida()

st.title("Trivia entre amigos")

nombre = st.text_input("Escribe tu nombre para empezar")

if nombre:
    total = len(st.session_state.orden)

    if st.session_state.mensaje:
        st.info(st.session_state.mensaje)

    if st.session_state.indice < total:
        pregunta, correcta = st.session_state.orden[st.session_state.indice]
        st.write(f"Pregunta {st.session_state.indice + 1} de {total}")
        st.subheader(pregunta)

        with st.form("respuesta", clear_on_submit=True):
            respuesta = st.text_input("Tu respuesta")
            enviado = st.form_submit_button("Responder")

        if enviado:
            if respuesta.strip().lower() == correcta.lower():
                st.session_state.puntos += 1
                st.session_state.mensaje = "my bien chaval"
            else:
                st.session_state.mensaje = f"eres una verguenza para el grupo. La respuesta era: {correcta}"
            st.session_state.indice += 1
            st.rerun()
    else:
        # Guarda el resultado una sola vez por partida
        if not st.session_state.guardado:
            with marcador["lock"]:
                marcador["resultados"].append({
                    "nombre": nombre,
                    "puntos": st.session_state.puntos,
                    "total": total,
                })
            st.session_state.guardado = True

        st.success(f"{nombre}, terminaste con {st.session_state.puntos} de {total} puntos.")
        if st.button("Jugar otra vez"):
            iniciar_partida()
            st.rerun()

# Ranking compartido, visible para todos
st.divider()
st.subheader("Ranking")
with marcador["lock"]:
    datos = sorted(marcador["resultados"], key=lambda r: r["puntos"], reverse=True)

if not datos:
    st.write("Todavía nadie ha terminado la trivia.")
else:
    for i, r in enumerate(datos, start=1):
        st.write(f"{i}. {r['nombre']}: {r['puntos']} de {r['total']}")