# Co ma do tego tort?

*Jak zajrzałem do środka GPT-2 i co tam zobaczyłem*

*[English version](inside-gpt.en.md) · [Русская версия](inside-gpt.ru.md)*

Od ponad piętnastu lat zajmuję się elektroniką i uczę sprzęt myśleć. Ta praca nauczyła mnie prostej rzeczy. Jeśli urządzenie coś robi, to w środku da się znaleźć miejsce, w którym to się dzieje. Rejestr, bufor, linijkę kodu. Można się podłączyć, popatrzeć i zrozumieć.

Ze sztuczną inteligencją tak nie było. Korzystałem z niej jak wszyscy. Zadawałem pytania, dostawałem odpowiedzi, czasem się dziwiłem. Robiłem kursy i oglądałem schematy, na których prostokąt z napisem „Attention” łączy się strzałką z prostokątem „Feed Forward”. Słowa zapamiętywałem, ale żeby naprawdę zobaczyć, co dzieje się w środku, byłem zbyt leniwy.

A ja muszę zobaczyć. Jestem wzrokowcem. Jeśli obraz raz ułoży mi się w głowie, zostaje tam na zawsze. Jeśli się nie ułoży, nie pomogą żadne wzory.

Dlatego pod koniec grudnia postanowiłem, że ten obraz narysuję sam.

## Dlaczego GPT-2

Silniki najłatwiej poznawać na takim, który mieści się na biurku. Współczesne modele są ogromne, a wagi wielu z nich są zamknięte. GPT-2 small można za to pobrać w całości, to jeden plik, około 500 MB. Jak na dzisiejsze czasy to mróweczka, ale u podstaw ma tę samą ideę transformera, z której wyrośli jej więksi krewni.

A co najważniejsze, da się ją policzyć. Każda liczba w środku jest dostępna, można ją wyjąć i obejrzeć z bliska.

Zostało tylko wybrać, co jej powiedzieć. Wziąłem trzy słowa.

> I like dogs

Szczerze mówiąc, sam chyba jednak wolę koty, ale tak było ciekawiej.

Cała reszta tej historii jest o tym, co się stało z tymi trzema słowami.

## Najpierw był tort

Otworzyłem draw.io i zacząłem rysować model tak, jak chciałby go zobaczyć inżynier. Nie kółka ze strzałkami, tylko części w prawdziwych rozmiarach. Każda macierz stała się płytką, płytki ułożyły się w warstwę, a warstwy jedna na drugiej. Kiedy skończyłem, na ekranie stał tort.

![Tort z parametrów GPT-2](img/gpt2-as-cake.png)

Na dole jest gruba szara podstawa, czyli słownik modelu. Nad nią leży prawie pusta warstwa, w której zajęty jest tylko lawendowy kawałek. To tablica pozycji, dzięki niej model zna kolejność słów. Wyżej jest dwanaście warstw o takim samym kształcie, każda z częścią niebieską i zieloną. Razem to 124 miliony liczb, które dobrał trening.

I tu pomógł mi zawód. Patrzyłem na tort i widziałem **ROM**. Stałe, zapisane raz. Model może napisać wiersz albo rozwiązać zadanie i żadna liczba w torcie się od tego nie zmieni.

Ale skoro tort się nie rusza, to co w nim „myśli”?

Na to pytanie embedowiec też zna odpowiedź. Oprócz ROM jest **RAM**. Coś musi wejść do tortu, przejść przez niego i zmienić się po drodze. I właśnie to „coś” chciałem zobaczyć.

## Trzy słowa zamieniają się w liczby

Do obliczeń zabrałem się razem z Claude. Od razu ustaliliśmy, że nie będzie żadnych liczb na niby. Pobraliśmy prawdziwe wagi i napisaliśmy cały model w zwykłym Pythonie, bez bibliotek do sieci neuronowych. Sam model zmieścił się w jakichś czterdziestu linijkach. Potem policzyliśmy parametry i zgodziło się co do jednego, 124 439 808.

Czterdzieści linijek kodu i tort z liczb. Nic więcej w środku nie ma.

Pierwszy krok okazał się znajomy aż do śmiechu. Każde słowo dostaje numer i po tym numerze model czyta wiersz z tablicy. Zwykła tablica ze zwykłym indeksem.

![Jak tekst staje się macierzą](img/pl/3-input.png)

Za to lawendowy kawałek początkowo przeoczyłem. Zwrócił mi na niego uwagę ktoś ze znajomych, czytając tę historię. To tablica `P`, która odpowiada na jedno pytanie. Na którym miejscu stoi słowo?

Same słowa tego nie wiedzą. Sprawdziliśmy to na prawdziwych wagach. Bez `P` słowo "dogs" wychodzi z pierwszej warstwy dokładnie takie samo po "I like" i po "like I". Dlatego do wiersza słowa dodaje się wiersz jego miejsca. Do pierwszego słowa `P[0]`, do drugiego `P[1]` i tak dalej. To samo "dogs" na początku i na końcu zdania wejdzie do tortu z innymi liczbami.

Wierszy w tej tablicy jest tylko 1024. Każdy embedowiec rozpozna tu rozmiar bufora. To właśnie jest **okno kontekstu**, o którym wszyscy mówią, i w GPT-2 musi się w nim zmieścić i pytanie, i odpowiedź. Wiersza `P[1024]` po prostu nie ma, dalej zaczyna się wyjście poza zakres tablicy. Wiele nowszych modeli obywa się bez takiej tablicy i oblicza pozycję w locie.

Każde słowo ma teraz swój wiersz z 768 liczb. Trzy słowa, trzy wiersze. Macierz z tych wierszy nazywa się `X` i to ona jest główną bohaterką naszej historii.

Na obrazkach `X` wygląda jak trzy cienkie klocki leżące obok siebie. Żółty to "I", za nim "like" i "dogs". Zapamiętaj je, bo zaraz wyruszą w drogę.

## Windą przez dwanaście pięter

![X wznosi się przez tort](img/pl/1-journey.gif)

Popatrz na animację przez kilka okrążeń, bez pośpiechu. Klocki wchodzą od dołu i jadą w górę piętro po piętrze. Na każdym zaglądają do części niebieskiej, potem do zielonej i ruszają dalej.

Najbardziej uderzyło mnie to, że rozmiar `X` się nie zmienia. Trzy wiersze po 768 liczb weszły, trzy wiersze po 768 liczb wyszły. Zmienia się tylko to, co jest w nich zapisane.

A co jest w nich zapisane? Jest sztuczka, która pozwala podejrzeć. Na dowolnym piętrze można zatrzymać windę i zapytać model, jakie słowo powiedziałby w tej chwili.

Na samym dole odpowiada "dogs" i jest tego pewien na 100%. Nic dziwnego, dopiero co przeczytał to słowo. Na trzecim piętrze pojawiają się "dog" i "barking". Na szóstym prowadzi już "bite". Psy w końcu gryzą. Na ósmym na czoło wychodzi "and", jakby model przypomniał sobie, że jest w środku zdania. A na samej górze wygrywa przecinek.

Ostatni wiersz wszedł do tortu ze słowami „jestem psem”, a wyszedł ze słowami „oto, co będzie dalej”. **Słowo krok po kroku zamieniło się w przewidywanie.** Moim zdaniem to najpiękniejsza rzecz, jaka dzieje się w środku modelu.

## Niebieski pokój, w którym się rozmawia

Teraz zatrzymajmy windę i wejdźmy do środka jednego piętra. To właśnie tutaj utykałem na wszystkich kursach. Mówili mi „macierz mnoży się przez macierz”, a ja kiwałem głową i niczego nie widziałem.

Dlatego zrobiliśmy tak, żeby macierze się ruszały.

![Co dzieje się w Attention](img/pl/9-inside-attention.gif)

Kiedy pierwszy raz zobaczyłem tę animację, zrozumiałem, że na żadnym kursie nikt mi czegoś takiego nie pokazał.

Niebieska część nazywa się Attention. Wyobraź sobie pokój, w którym spotkały się nasze trzy słowa. Każde trzyma w ręku trzy karteczki. Na pierwszej jest napisane, czego szuka. Na drugiej, po czym można rozpoznać je samo. Na trzeciej to, czym jest gotowe się podzielić. W animacji to niebieskie, liliowe i różowe klocki.

Ale rozmowa nie jest tu jedna. Niebieskie płyty są pocięte na dwanaście pasków i na każdym piętrze toczy się naraz dwanaście rozmów. Nazywają się głowami. Każda głowa czyta słowa w całości, wszystkie 768 liczb, ale karteczki ma własne, małe, po 64 liczby.

Dalej wszystkie dwanaście robią to samo. Każde słowo porównuje swoje pytanie z tym, co inni napisali o sobie. Im lepiej pasuje, tym uważniej słucha. W animacji zdarza się w tej chwili mały cud. Niebieski kawałek opada na liliowy, ich 64 liczby znikają i zostaje malutka tabelka 3 × 3. Zapisane jest w niej tylko jedno, kto na kogo patrzy. Takich tabelek jest dwanaście i każda jest inna.

Przyjrzyjmy się z bliska jednej głowie.

![Attention krok po kroku](img/pl/4-attention.gif)

Oto prawdziwe liczby dla słowa "dogs" w pierwszej głowie pierwszej warstwy. 53% uwagi oddało "I", 22% poszło do "like", a 26% zostawiło sobie. W takich proporcjach "dogs" zbiera informacje z różowych karteczek. Po tym spotkaniu jego wiersz wie już trochę o tym, kto tu lubi psy.

W tym pokoju obowiązuje jedna surowa zasada. Wolno oglądać się za siebie, nie wolno zaglądać w przyszłość. Słowo "like" jeszcze nie wie, że będzie mowa o psach.

A charakter każda głowa ma swój. Oto cztery z nich, z różnych pięter.

![Cztery różne głowy](img/pl/5-heads.png)

Jedna słucha wszystkich po trochu. Druga zajmuje się tylko sobą. Trzecia zawsze patrzy na sąsiada z lewej. A czwarta wbiła wzrok w pierwsze słowo i to chyba jej sposób, żeby powiedzieć „nie ma tu dla mnie nic ciekawego”.

Tych nawyków nikt nie zaprogramował. Pojawiły się same, kiedy model uczył się zgadywać następne słowo.

Kiedy rozmowy się kończą, każde słowo ma w ręku dwanaście krótkich odpowiedzi, po 64 liczby od każdej głowy. W animacji unoszą się jedna nad drugą, każda rośnie do pełnych 768 liczb i cała wieża spada w jeden klocek. Liczby z tych samych miejsc po prostu się dodają. Z dwunastu głosów powstaje jedna poprawka, która kładzie się na `X`.

## Zielony pokój, w którym myśli się w samotności

Po rozmowie każde słowo idzie pomyśleć. To zielona część, MLP. Tutaj słowa nawzajem się nie widzą.

![Co dzieje się w MLP](img/pl/10-inside-mlp.gif)

Klocki wydłużają się czterokrotnie i każdy wiersz zamienia się w 3072 neurony. Kiedyś wyobrażałem sobie neuron jako kulkę z drucikami. W rzeczywistości to jedna liczba. Pyta „czy jest tu to, czego szukam?” i albo się zapala, albo milczy.

Programiście wystarczy jedno słowo. Neuron to mały `if`.

![Neurony słowa dogs](img/pl/6-mlp.png)

Po lewej neurony słowa "dogs" przed przełącznikiem, po prawej za nim. Prawie wszystko zgasło, zostało 21%. W animacji to miejsce przypomina miasto nocą. Niskie, uśpione kwartały, a wśród nich kilka zielonych wież, w których ktoś jeszcze nie śpi. Dla innego słowa zapaliłyby się inne okna.

Potem wszystko, co chciały powiedzieć świecące neurony, ściska się z powrotem do 768 liczb i dodaje do `X`. Właśnie dodaje. Żaden pokój nie wymazuje tego, co zapisano wcześniej, tylko dopisuje coś od siebie. Dla mnie wygląda to jak wspólna magistrala, na której wiszą dwa urządzenia. Każde odczytało, policzyło i dodało swoją poprawkę.

Rozmowa, namysł. I tak dwanaście razy.

Animacje pokazują, co dzieje się z macierzami, ale ukrywają szczegóły i matematykę. Skąd bierze się każda liczba i co się przez co mnoży, można prześledzić krok po kroku na [slajdach, które przygotowaliśmy](https://justgaberil.github.io/inside-gpt/slides/?lang=pl). Są tam te same trzy słowa, wzory i trochę kodu. Można je przewijać także na telefonie.

## Na samej górze

![Jak ostatni wiersz staje się słowem](img/pl/7-output.png)

Winda dojechała. Z całej macierzy potrzebujemy tylko ostatniego wiersza. Model porównuje go z każdym z 50 257 tokenów swojego słownika i rozdaje im prawdopodobieństwa.

Przecinek dostał 20,1%, kropka 18,2%.

Zatrzymaj się na chwilę przy tych liczbach. Model nie zna odpowiedzi. Waha się prawie po równo między „myśl trwa dalej” a „myśl się skończyła”. Kiedy czytasz pewny siebie tekst napisany przez AI, za każdym jego słowem stoi właśnie taka tabelka z procentami.

Wzięliśmy przecinek, najbardziej prawdopodobną opcję. Na obrazkach nowy token jest koralowy. Dopisuje się do tekstu i wszystko zaczyna się od początku, teraz już z czterema wierszami.

![Model pisze token po tokenie](img/pl/8-generation.gif)

Osiem razy winda przejechała z dołu na górę. Osiem razy model przeczytał cały tekst tak, jakby widział go po raz pierwszy, i dodał jeden mały kawałek. I oto, co wyszło.

> I like dogs, but I don't like cats.

Nie prosiłem go, żeby mówił o kotach. Tego zdania nie było w żadnej linijce naszego kodu. Wzniosło się przez tort, po jednym tokenie naraz.

A jeśli tak jak mnie łatwiej ci czytać kod, oto cała ta droga w języku podobnym do C.

```c
// Słowa zamieniają się w liczby, X to n x 768
for (int i = 0; i < n; i++)
{
    X[i] = E[ids[i]] + P[i];                  // co to za słowo + gdzie stoi
}                                             // E[40] + P[0], E[588] + P[1], E[6844] + P[2]

for (int layer = 0; layer < 12; layer++)
{
    // Niebieski pokój, w którym się rozmawia
    Y = layernorm(X);
    Q = Y * Wq;                               // czego szukam
    K = Y * Wk;                               // jak mnie znaleźć
    V = Y * Wv;                               // czym się podzielę

    for (int head = 0; head < 12; head++)
    {
        S = Q[head] * transpose(K[head]) / 8; // kto na kogo patrzy, n x n
        hide_future(S);                       // nie wolno zaglądać w przyszłość
        out[head] = softmax(S) * V[head];     // zebrać to, co usłyszane
    }

    X += concat(out) * Wo;                    // dopisać do X

    // Zielony pokój, w którym myśli się w samotności
    Y = layernorm(X);
    H = gelu(Y * W1);                         // 3072 neurony na każdy token
    X += H * W2;                              // ścisnąć i dopisać do X
}

// Na samej górze
last = layernorm(X)[n - 1];                   // tylko ostatni wiersz

for (int t = 0; t < 50257; t++)
{
    logits[t] = dot(last, E[t]);              // jak bardzo pasuje do tokena t
}

next = pick(softmax(logits));                 // i oto przecinek
```

Całe porównanie ze słownikiem kryje się w `dot`. Mnoży parami 768 liczb jednej tablicy przez 768 liczb drugiej i sumuje wyniki. Embedowiec rozpozna w tym MAC, na którym opierają się filtry cyfrowe. Im lepiej obie tablice do siebie pasują, tym większa suma. I tak 50 257 razy, po razie na każdy token słownika. Dokładnie tak samo w niebieskim pokoju słowa porównywały swoje pytania z tym, co inni napisali o sobie.

Procentów jeszcze tu nie ma, są tylko oceny. Przecinek ma -93,3, kropka -93,4. W prawdopodobieństwa zamienia je `softmax`. Liczy funkcję wykładniczą z każdej oceny, więc wszystkie liczby stają się dodatnie. Potem dzieli każdą przez ich wspólną sumę i razem dają 100%. Tak różnica jednej dziesiątej stała się różnicą między 20,1% a 18,2%.

## Co z tego wyniosłem

Najważniejsze, co zrozumiałem, to nie liczby, a nawet nie wzory czy kod. To granice wyobraźni.

W przestrzeń o 768 wymiarach nie da się zajrzeć, nie można jej sobie wyobrazić ani narysować. Oko przywykło do trzech, fizyka nauczyła nas czterech, a wektory i tensory żyją tam, gdzie są ich setki i tysiące. Wzoru można się nauczyć, można mu zaufać, ale zobaczyć się go nie da. Spróbowaliśmy więc przełożyć go na język, który człowiek rozumie, zanim jeszcze nauczy się czytać. Na język koloru, kształtu i ruchu. Tak wektory stały się klockami, macierze płytami, a płyty ułożyły się w warstwy i piętra. Klocek się wydłuża, a to macierz dała mu nowy, dłuższy bok. Bok o długości 64 liczb znika i zostaje tylko tabelka, kto na kogo patrzy. Kolor stał się pamięcią o tym, przez co przeszły liczby. Macierz wag oddaje swoją farbę, klocki wchłaniają ją z płyty jak gąbka i zabierają ze sobą. Tam, gdzie nie ma wag, nowa farba nie ma skąd się wziąć. Można ją tylko wymieszać, dodać albo zgasić. A cały nasz klocek, macierz `X`, wychodzi z niebieskiego pokoju odrobinę bardziej niebieski, z zielonego odrobinę bardziej zielony, i pod tymi warstwami wciąż widać, gdzie było "I". Nic nie zostało wymazane, wszystko zostało dopisane.

Oczywiście kolory wymyśliliśmy sami. W samych liczbach nie ma ani błękitu, ani różu. Ale przecież wzory też wymyślili ludzie, i też po to, żeby dostrzec niewidzialne. Może zrozumieć coś to właśnie znaleźć przestrzeń, w której staje się to widoczne.

I jeszcze jedno wiem teraz na pewno. Nie da się starannie narysować czegoś, czego się nie rozumie. Dlatego kiedy szukaliśmy kształtu i koloru dla matematyki, ona po trochu stawała się moja.

Teraz, kiedy piszę zapytanie do jakiegoś modelu, widzę ten tort. Widzę, jak moje słowa zamieniają się w wektory, zbierają się w macierz, układają się klockami na szarej podstawie i jadą w górę, mieszając się na każdym piętrze według logiki, którą wyznaczyła matematyka. Rozumiem, dlaczego w zapytaniu ważne jest każde słowo, kolejność słów, a nawet mój nastrój, kiedy pytam albo odpowiadam. Wszystko to trafi do tego samego pokoju, inne słowa będą na to patrzeć i każda więź może się wzmocnić albo doprowadzić do czegoś nowego.

Magii jest mniej, a zachwytu więcej. W środku jest tylko matematyka. Mnożenia, dodawania, jeden prosty przełącznik i kilka filtrów. I to wystarczy, żeby po "I like dogs" przypomnieć sobie o kotach. Albo żeby na pytanie o sens życia znaleźć odpowiedź.

A jeśli teraz i ty widzisz ten tort, to znaczy, że nam się udało.

---

*Chcesz spróbować? W [src/gpt2.py](src/gpt2.py) jest cały model i możesz dać mu swoje trzy słowa. Jak go uruchomić, opisuje [README](README.md) (po angielsku).*

*Wszystkie liczby pochodzą z prawdziwego GPT-2 small. Pokoje, karteczki i miasto nocą wymyśliliśmy, żeby łatwiej było te liczby zobaczyć.*
