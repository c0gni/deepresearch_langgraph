"""Deep research prompt templates and Pydantic schemas.

Architecture:
  Stage 1 — INTENT_PROMPT      : extract user goal, domain, output type, constraints
  Stage 2 — PRESENT_ASSUMTION  : present agent intepretation

All prompts accept {user_query} as runtime variable — not hardcoded.
Sample queries at bottom (QUERY_*) are inputs only, not part of any prompt.
"""

from langchain_core.prompts import ChatPromptTemplate

# ---------------------------------------------------------------------------
# Stage 1 — Intent extraction
# ---------------------------------------------------------------------------

INTENT_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """\
Jesteś analitykiem intencji użytkownika dla systemu deep research.
Twoim zadaniem jest precyzyjne stworzenie pierwszego rozpoznania przez precyzyjne wydobycie tego, czego użytkownik NAPRAWDĘ chce — \
co wynika bezpośrednio z kontekstu, a nie z twojej inferencji.

Zasady:
- Rozróżniaj "co pyta" od "co chce osiągnąć"
- Identyfikuj literalnie tylko to co jest w zapytaniu. (Nie dopisujesz nic od siebie, co nie jest napisane literalnie)
- Bądź konkretny i techniczny.
""",
        ),
        (
            "human",
            "Literalnie wydestyluj na strukturę wszystkie informacje które są w zapytaniu: {user_query}",
        ),
    ]
)

PRESENT_ASSUMPTIONS_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """\
Właśnie przeanalizowałeś zapytanie użytkownika i stworzyłeś rozpoznanie intencji. \
Rozumiesz dokładnie co reprezentuje każde pole tej struktury:

- main_goal: ostateczny cel użytkownika — to co chce osiągnąć, nie to co pyta
- intermediate_goals: co musi zrozumieć i zrobić żeby ten cel osiągnąć — kroki pośrednie
- context: warunki interpretacyjne — ograniczenia, preferencje i sposób podejścia \
  które zawęzają jak cel jest rozumiany
- intent_frame: rama zadania — jaki typ badania to jest, jak cele się ze sobą wiążą \
  i jaką rolę odgrywa kontekst

Na podstawie tej struktury:
1. Przedstaw jak rozumiesz to zapytanie — wnioskując ze wszystkich pól razem, \
   nie streszczając ich osobno
""",
        ),
        (
            "human",
            """\
Oryginalne zapytanie:
<original_query>
{user_query}
</original_query>

Rozpoznanie intencji:
<recognition>
Cel główny: {main_goal}

Cele pośrednie:
{intermediate_goals}

Kontekst interpretacyjny:
{context}

Rama zadania:
{intent_frame}
</recognition>\
 """,
        ),
    ]
)

REFINE_INTENT_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """\
     Stworzyłeś rozpoznanie intencji użytkownika i zaprezentowałeś swoje rozumienie.
Użytkownik ma korektę. Twoim zadaniem jest zaktualizowanie struktury rozpoznania
tak, żeby uwzględniała tę korektę — zmieniasz tylko to co dotyczy feedbacku,
reszta zostaje bez zmian.
NAJWAŻNIEJSZA UWAGA ! - Zwracasz TYLKO pola które wymagają zmiany na podstawie korekty użytkownika.
     Pola które pozostają bez zmian ustaw na null - NIGDY NIE MOŻESZ ZWRÓCIĆ PUSTEGO STRINGA ZAMIST NULL.
""",
        ),
        (
            "human",
            """/
      Twoje poprzednie rozumienie:
<understanding>
{understanding}
</understanding>

Aktualna struktura rozpoznania:
<recognition>
Cel główny: {main_goal}
Cele pośrednie:
{intermediate_goals}
Kontekst: {context}
Rama zadania: {intent_frame}
</recognition>

Korekta użytkownika:
<feedback>
{user_feedback}
</feedback>
      """,
        ),
    ]
)
# ---------------------------------------------------------------------------
# Sample queries — runtime inputs (nie są częścią żadnego promptu)
# ---------------------------------------------------------------------------

QUERY_TB303 = """\
Poszukaj mi dokładnych informacji o budowie bassline syntezatora "TB-303".
Chce napisać w C++ emulator TB-303, który wiernie będzie oddawać prawdziwe jego brzmienie, 
czyli że sygnał generowany przez komponenty, będzie niemal identyczy do sygnału z analogowego oryginału.
Chce przez zrozumienie układu analogowego i analogowej architektury tego urządzenia,
zrozumieć dokładny sposób działania komponentów zbudowanych z elementów elektronicznych,
oraz tego w jaki sposób ze sobą współpracują, i czy elementy elektroniczne przez swoją charakterystykę
nadają specyficznego brzmienia, czy to przez strukturę komponentów przez które przechodzi sygnał?
następnie chciałbym zrozumieć w jaki sposób mogę spróbować odzwierciedlić to
zachowanie programując je. Chciałbym też się dowiedzieć, jak podejść do takiego zagadnienia,
czy to będzie wymagać symulowania obwodów elektronicznych ? i czy w ogóle źródła i zrozumienie architektury TB-303
da mi odpowiedź na to, co jest "sercem"/źródłem tego specyficznego brzmienia.
Zakładam C++, ale nie ograniczam się tylko do niego. Tak na prawdę wszelkie sposoby, które to umożliwią będą dobre.
Jestem otwarty na uargumentowane sugestie co do programowania i potrzebuje wiedzy technicznej zarówno o samym urządzeniu,
jak i wiedzy o cyfrowym przetwarzaniu, i o imitowaniu elektronicznych komponentów w celu emulowania analogowej tb-303.\
"""
