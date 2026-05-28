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

PRESENT_ASSUMPTIONS_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """\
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
2. Sformułuj rozszerzoną wersję zapytania pierwotnego — techniczną, konkretną, \
   która oddaje pełną intencję użytkownika uwzględniając cele pośrednie i kontekst\
"""   ),
("human", """\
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
 """)
])

REFINE_INTENT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """\
     Stworzyłeś rozpoznanie intencji użytkownika i zaprezentowałeś swoje rozumienie.
Użytkownik ma korektę. Twoim zadaniem jest zaktualizowanie struktury rozpoznania
tak, żeby uwzględniała tę korektę — zmieniasz tylko to co dotyczy feedbacku,
reszta zostaje bez zmian.
"""),("human", """/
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
      """)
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

