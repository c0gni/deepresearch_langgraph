# DeepResearch

Projekt agenta AI, szukającego źródeł, a z nich informacji na zadany temat.

## Założenia projektowe

Jest przewidziany kilku stopniowy flow, dzielący się na:

1. Rozpoznanie wstępne.
2. Planowanie researchu.
3. Research.
4. Ustrukturyzowanie i sformatowanie wyniku.

Każdy z punktów jest osobno przygotowanym etapem.

### Rozpoznanie wstępne

Struktura `InitialRecognition` wyróżnia 4 pola:

**main_goal** - główny cel użytkownika  
**intermediate_goals** - cele pośrednie — co user musi zrozumieć i zrobić żeby cel osiągnąć  
**context** - warunki interpretacyjne — ograniczenia, preferencje, pośrednie środki do celu  
**intent_frame** - rama zadania — jaki typ badania to jest i jak pola się ze sobą wiążą

Zasada: model wyciąga **literalnie tylko to co jest w zapytaniu** — nie dopisuje własnej wiedzy.

### Prezentacja interpretacji

Po rozpoznaniu, node `present_intent` generuje strukturę `IntentPresentation` z polem `understanding` — model syntetyzuje wszystkie 4 pola `InitialRecognition` w spójny opis: "rozumiem, że chcesz...". Pokazywane userowi do zatwierdzenia.

User może:
- **a** — zaakceptować i przejść dalej
- **e** — poprawić konkretny aspekt interpretacji (idzie do `refine_intent` który patches `InitialRecognition`)
- **n** — doprecyzować zapytanie od nowa (oryginalne zapytanie + doprecyzowanie trafia ponownie do `extract_intent`)

### Znana zła decyzja do zmiany

`IntentPresentation` zawiera pole `expanded_query` — rozszerzone zapytanie generowane przez model na podstawie `InitialRecognition`. Problem: model uzupełnia je własną wiedzą (halucynacje domenowe), co jest sprzeczne z filozofią Stage 2 który ma być tylko lustrem intencji usera, nie researchu.

Do zmiany: `expanded_query` powinno zniknąć z `IntentPresentation`. Rola rozszerzonych zapytań przechodzi do Stage 3 (Research) — gdzie per każdy `intermediate_goal` generowane jest zapytanie do `web_search`, już po zatwierdzeniu intencji przez usera.
