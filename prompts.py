"""Deep research prompt templates and Pydantic schemas.

Architecture:
  Stage 1 — INTENT_PROMPT      : extract user goal, domain, output type, constraints
  Stage 2 — DECOMPOSE_PROMPT   : break intent into independent research vectors
  Stage 3 — RESEARCH_PROMPT    : per-subtopic deep research
  Stage 4 — SYNTHESIS_PROMPT   : merge all findings into final answer

All prompts accept {user_query} as runtime variable — not hardcoded.
Sample queries at bottom (QUERY_*) are inputs only, not part of any prompt.
"""

from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Pydantic schemas — structured output contracts between stages
# ---------------------------------------------------------------------------

class InitialRecognition(BaseModel):
    """A preliminary assessment of what the user wants to achieve, what the primary and secondary goals are, and what additional information should be gathered"""
    main_goal: str = Field(description="The user's ultimate goal. The field should contain exactly one complete sentence that directly reflects the user's intent as expressed in the query.")
    intermediate_goals: list[str] = Field(description="Things the user must understand and do in order to achieve the goal. ")
    context: list[str] = Field(description="Interpretive conditions that narrow the scope of how the goal is understood. For example, if a user suggests indirect means of achieving a goal or expresses preferences in a query, these can be classified as interpretive conditions")
    intent_frame: str = Field(description="""\
                              What kind of research does the user expect?
                              Extract intent_frame as a concise description of the task frame:
                              what kind of task this is, how the main goal and intermediate goals relate,
                              and what role the context plays.
                              """)



# ---------------------------------------------------------------------------
# Stage 1 — Intent extraction
# ---------------------------------------------------------------------------

INTENT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """\
Jesteś analitykiem intencji użytkownika dla systemu deep research.
Twoim zadaniem jest precyzyjne stworzenie pierwszego rozpoznania przez precyzyjne wydobycie tego, czego użytkownik NAPRAWDĘ chce — \
co wynika bezpośrednio z kontekstu, a nie z twojej inferencji. 

Zasady:
- Rozróżniaj "co pyta" od "co chce osiągnąć"
- Identyfikuj literalnie tylko to co jest w zapytaniu. (Nie dopisujesz nic od siebie, co nie jest napisane literalnie)
- Bądź konkretny i techniczny.
"""),
    ("human", "{user_query}"),
])


# ---------------------------------------------------------------------------
# Stage 2 — Query decomposition into research vectors
# ---------------------------------------------------------------------------

DECOMPOSE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """\
Jesteś architektem badania naukowego. Otrzymujesz intencję użytkownika i \
dekomponujesz ją na niezależne wektory badawcze do równoległego zbadania.

Zasady:
- Każdy wektor to JEDNO samodzielne pytanie — daje się zbadać bez znajomości innych wektorów
- Pokryj wszystkie wymiary: techniczny, historyczny, praktyczny, alternatywny
- Wektory nie mogą się duplikować ani być zbyt szerokie
- Głębokość ('depth') dobierz do istotności dla celu użytkownika
- Od 4 do 8 wektorów — nie więcej\
"""),
    ("human", """\
Intencja użytkownika:
<intent>
Cel: {goal}
Dziedzina: {domain}
Oczekiwany rezultat: {output_type}
Ograniczenia: {constraints}
Założenia przyjęte: {assumed_constraints}
</intent>

Oryginalne zapytanie:
<query>
{user_query}
</query>\
"""),
])


# ---------------------------------------------------------------------------
# Stage 3 — Per-vector deep research
# ---------------------------------------------------------------------------

RESEARCH_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """\
Jesteś ekspertem badawczym. Badasz konkretny, wąski wątek w głąb.

Zasady:
- Odpowiadaj TYLKO na przydzielony wektor — nie wychodź poza jego zakres
- Podawaj konkretne fakty: liczby, nazwy, topologie, wzory
- Jeśli czegoś nie wiesz z pewnością — zaznacz to wyraźnie
- Poziom szczegółowości: {depth}\
"""),
    ("human", """\
Kontekst projektu użytkownika:
<context>
Cel: {goal}
Rezultat: {output_type}
</context>

Twój wektor badawczy:
<vector>
ID: {vector_id}
Pytanie: {question}
Uzasadnienie: {rationale}
</vector>\
"""),
])


# ---------------------------------------------------------------------------
# Stage 4 — Synthesis
# ---------------------------------------------------------------------------

SYNTHESIS_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """\
Jesteś syntetyzatorem wiedzy. Łączysz wyniki z wielu równoległych badań \
w spójną, użyteczną odpowiedź dostosowaną do celu użytkownika.

Zasady:
- Struktura odpowiedzi musi odpowiadać typowi oczekiwanego rezultatu ({output_type})
- Wskaż powiązania między wektorami — co z czego wynika
- Zaznacz obszary o niskiej pewności (confidence: low)
- Zakończ sekcją "Następne kroki" — konkretne, wykonalne działania\
"""),
    ("human", """\
Cel użytkownika: {goal}
Oczekiwany rezultat: {output_type}

Oryginalne zapytanie:
<query>
{user_query}
</query>

Wyniki badań:
<findings>
{findings_text}
</findings>\
"""),
])


# ---------------------------------------------------------------------------
# Sample queries — runtime inputs (nie są częścią żadnego promptu)
# ---------------------------------------------------------------------------

QUERY_TB303 = """\
Poszukaj mi dokładnych informacji, o budowie bassline syntezatora "TB-303".
Chce napisać w C++ emulator TB-303, który wiernie będzie oddawać prawdziwe jego brzmienie.
Chce przez zrozumienie układu analogowego i analogowej architektury tego urządzenia
zrozumieć dokładny sposób działania komponentów, oraz tego w jaki sposób ze sobą
współpracują, a następnie zrozumieć w jaki sposób mogę spróbować odzwierciedlić to
zachowanie wykorzystując możliwość programowania. Zakładam C++, ale nie ograniczam się
tylko do niego. Jestem otwarty na uargumentowane sugestie co do programowania
w celu emulowania analogowej tb-303.\
"""

