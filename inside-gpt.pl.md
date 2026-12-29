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

<img src="img/gpt2-as-cake.png" alt="Tort z parametrów GPT-2" width="100%">

Na dole jest gruba szara podstawa, czyli słownik modelu. Nad nią leży prawie pusta warstwa, w której zajęty jest tylko lawendowy kawałek. To tablica pozycji, dzięki niej model zna kolejność słów. Wyżej jest dwanaście warstw o takim samym kształcie, każda z częścią niebieską i zieloną. Razem to 124 miliony liczb, które dobrał trening.

I tu pomógł mi zawód. Patrzyłem na tort i widziałem **ROM**. Stałe, zapisane raz. Model może napisać wiersz albo rozwiązać zadanie i żadna liczba w torcie się od tego nie zmieni.

Ale skoro tort się nie rusza, to co w nim „myśli”?

Na to pytanie embedowiec też zna odpowiedź. Oprócz ROM jest **RAM**. Coś musi wejść do tortu, przejść przez niego i zmienić się po drodze. I właśnie to „coś” chciałem zobaczyć.

## Trzy słowa zamieniają się w liczby

Do obliczeń zabrałem się razem z Claude. Od razu ustaliliśmy, że nie będzie żadnych liczb na niby. Pobraliśmy prawdziwe wagi i napisaliśmy cały model w zwykłym Pythonie, bez bibliotek do sieci neuronowych. Sam model zmieścił się w jakichś czterdziestu linijkach. Potem policzyliśmy parametry i zgodziło się co do jednego, 124 439 808.

Czterdzieści linijek kodu i tort z liczb. Nic więcej w środku nie ma.

Pierwszy krok okazał się znajomy aż do śmiechu. Tekst tnie się na kawałki, które nazywają się **tokenami**. U nas każde słowo stało się jednym tokenem, ale długie słowo może rozpaść się na kilka. Każdy token dostaje numer i po tym numerze model czyta wiersz z tablicy. Zwykła tablica ze zwykłym indeksem. Na tym słowa się kończą, dalej w torcie żyją już tylko tokeny, a każdy z nich to wiersz liczb.

![Jak tekst staje się macierzą](img/pl/3-input.png)

Za to lawendowy kawałek początkowo przeoczyłem. Zwrócił mi na niego uwagę ktoś ze znajomych, czytając tę historię. To tablica `P`, która odpowiada na jedno pytanie. Na którym miejscu stoi token?

Same tokeny tego nie wiedzą. Sprawdziliśmy to na prawdziwych wagach. Bez `P` token "dogs" wychodzi z pierwszej warstwy dokładnie taki sam po "I like" i po "like I". Dlatego do wiersza tokena dodaje się wiersz jego miejsca. Do pierwszego tokena `P[0]`, do drugiego `P[1]` i tak dalej. To samo "dogs" na początku i na końcu zdania wejdzie do tortu z innymi liczbami.

Wierszy w tej tablicy jest tylko 1024. Każdy embedowiec rozpozna tu rozmiar bufora. To właśnie jest **okno kontekstu**, o którym wszyscy mówią, i w GPT-2 musi się w nim zmieścić i pytanie, i odpowiedź. Wiersza `P[1024]` po prostu nie ma, dalej zaczyna się wyjście poza zakres tablicy. Wiele nowszych modeli obywa się bez takiej tablicy i oblicza pozycję w locie.

Każdy token ma teraz swój wiersz z 768 liczb. Trzy tokeny, trzy wiersze. Macierz z tych wierszy nazywa się `X` i to ona jest główną bohaterką naszej historii.

Na obrazkach `X` wygląda jak trzy cienkie klocki leżące obok siebie. Żółty to "I", za nim "like" i "dogs". Zapamiętaj je, bo zaraz wyruszą w drogę.

## Windą przez dwanaście pięter

<img src="img/pl/1-journey.gif" alt="X wznosi się przez tort" width="100%">

Popatrz na animację przez kilka okrążeń, bez pośpiechu. Klocki wchodzą od dołu i jadą w górę piętro po piętrze. Na każdym zaglądają do części niebieskiej, potem do zielonej i ruszają dalej.

Najbardziej uderzyło mnie to, że rozmiar `X` się nie zmienia. Trzy wiersze po 768 liczb weszły, trzy wiersze po 768 liczb wyszły. Zmienia się tylko to, co jest w nich zapisane.

A co jest w nich zapisane? Jest sztuczka, która pozwala podejrzeć. Na dowolnym piętrze można zatrzymać windę i zapytać model, jaki token podałby w tej chwili.

Na samym dole odpowiada "dogs" i jest tego pewien na 100%. Nic dziwnego, dopiero co przeczytał ten token. Na trzecim piętrze pojawiają się "dog" i "barking". Na szóstym prowadzi już "bite". Psy w końcu gryzą. Na ósmym na czoło wychodzi "and", jakby model przypomniał sobie, że jest w środku zdania. A na samej górze wygrywa przecinek.

Ostatni wiersz wszedł do tortu ze słowami „jestem psem”, a wyszedł ze słowami „oto, co będzie dalej”. **Token krok po kroku zamienił się w przewidywanie.** Moim zdaniem to najpiękniejsza rzecz, jaka dzieje się w środku modelu.

## Niebieski pokój, w którym poświęca się uwagę

Teraz zatrzymajmy windę i wejdźmy do środka jednego piętra. To właśnie tutaj utykałem na wszystkich kursach. Mówili mi „macierz mnoży się przez macierz”, a ja kiwałem głową i niczego nie widziałem.

Dlatego zrobiliśmy tak, żeby macierze się ruszały.

<img src="img/pl/9-inside-attention.gif" alt="Co dzieje się w Attention" width="100%">

Kiedy pierwszy raz zobaczyłem tę animację, zrozumiałem, że na żadnym kursie nikt mi czegoś takiego nie pokazał.

Niebieska część nazywa się **Attention**. Macierz `X` ma trzy wiersze, po jednym na każdy token. Na początku animacji kopiuje się trzy razy i każda kopia opada na swoją płytę. Płyta to macierz wag, przez którą kopia się mnoży. W górę unoszą się już trzy nowe macierze, każda w kolorze swojej płyty.

To trzy spojrzenia na te same tokeny i każde ma swoje zadanie. Błękitna `Q` i liliowa `K` służą do porównywania tokenów między sobą. Różowa `V` to to, co tokeny sobie przekażą. Nazwy są takie jak przy wyszukiwaniu w bazie danych, Query, Key i Value, czyli zapytanie, klucz i wartość. Dlatego często mówi się, że w `Q` token pyta, w `K` pokazuje, po czym go rozpoznać, a w `V` oddaje treść. Ale nikt tych pytań tam nie zapisał. To po prostu liczby, które dobrał trening. A sama macierz `X` stoi z boku i czeka, bo przyda się jeszcze na końcu.

Ale porównanie nie jest tu jedno. Płyty są „pocięte” na dwanaście pasków i na każdym piętrze tokeny porównują się naraz na dwanaście różnych sposobów. Każdy taki sposób nazywa się głową. Samego tokena nikt przy tym nie tnie. Każda głowa czyta wszystkie jego 768 liczb, a oddaje dwanaście razy mniej, swoje 64. Dlatego każda głowa ma własne, małe `Q`, `K` i `V`.

Dalej wszystkie dwanaście głów robi to samo. Głowa bierze wiersz `Q` jednego tokena i porównuje go z wierszem `K` drugiego. Liczby mnożą się parami, wszystko się sumuje i z dwóch wierszy zostaje jedna liczba. Im jest większa, tym lepiej te tokeny do siebie pasują. I tak dla każdej pary. Potem te oceny zamieniają się w udziały uwagi, dokładnie 100% na każdy token.

W animacji wygląda to jak mały cud. Błękitny kawałek opada na liliowy, ich 64 liczby znikają i zostaje malutka tabelka 3 × 3. Zapisane jest w niej tylko jedno, kto na kogo patrzy i jak uważnie. Takich tabelek jest dwanaście, po jednej na głowę, i każda jest inna.

Trzy na trzy jest tu tylko dlatego, że mamy trzy tokeny. Napisz zapytanie na sto tokenów, a każda tabelka będzie miała 100 × 100, czyli już dziesięć tysięcy liczb. Tekst dwa razy dłuższy, tabelka cztery razy większa. A jeśli wypełnić całe okno kontekstu, wyjdzie 1024 × 1024, ponad milion liczb w każdej głowie.

Weźmy pierwszą głowę pierwszej warstwy i token "dogs". Trochę ponad połowę uwagi oddał "I", jedną piątą "like", a jedną czwartą zostawił sobie. W takich proporcjach "dogs" zbiera informacje z różowej `V`. Po tym spotkaniu jego wiersz wie już trochę o tym, kto tu lubi psy.

Token "dogs" ma szczęście, jest ostatni i widzi wszystkich. Za to "like" widzi tylko "I" i siebie, "dogs" jest przed nim zakryty. Wolno oglądać się za siebie, nie wolno zaglądać w przyszłość. Powód jest prosty. Model uczył się zgadywać następny token, a jeśli mu go pokazać, nie będzie czego zgadywać. Dlatego w każdej tabelce pola z przyszłością są zamknięte, na obrazku poniżej to krzyżyki.

A charakter każda głowa ma swój. Oto cztery z dwunastu, wszystkie z pierwszego piętra. Im wyższa wieża, tym więcej uwagi.

![Cztery różne głowy](img/pl/5-heads.png)

Pierwsza słucha wszystkich po trochu. W drugiej każdy token zajmuje się tylko sobą. W piątej każdy ma swoje przyzwyczajenie, "like" patrzy na "I", a "dogs" prawie wyłącznie na siebie. A w ósmej odwrotnie, patrzą na innych, a siebie prawie nie zauważają.

A to tylko jedno piętro. Jest ich dwanaście, na każdym po dwanaście głów, razem 144. Na piątym jest na przykład głowa, która patrzy dokładnie jeden token wstecz. A na szóstym jedna wbiła wzrok w pierwszy token i to chyba jej sposób, żeby powiedzieć „nie ma tu dla mnie nic ciekawego”.

Tych nawyków nikt nie zaprogramował! Pojawiły się same, kiedy model uczył się zgadywać następny token.

Kiedy wszystkie głowy skończą, dwanaście krótkich odpowiedzi rośnie do pełnych 768 liczb i sumuje się w jedną. Z dwunastu głosów powstaje jedna poprawka, która kładzie się na `X`.

## Zielony pokój, w którym myśli się w samotności

Po spojrzeniu na innych każdy token idzie pomyśleć. To zielona część, **MLP** (Multilayer Perceptron, perceptron wielowarstwowy). Tutaj tokeny nawzajem się nie widzą.

Ta część jest dużo starsza od niebieskiej. Sam perceptron wymyślono jeszcze w 1958 roku, a w latach 80. nauczono się porządnie trenować te wielowarstwowe. Ale z tekstem, o ile wiem, długo im nie szło. Brakowało mocy obliczeniowej i danych, a do tego brakowało uwagi. Perceptron widział tylko kilka ostatnich słów, a wszystko, co było wcześniej, dla niego nie istniało. Niebieski pokój to naprawił. Najpierw tokeny zbierają informacje od siebie nawzajem i dopiero potem stary dobry perceptron nad nimi myśli.

<img src="img/pl/10-inside-mlp.gif" alt="Co dzieje się w MLP" width="100%">

W animacji przez płyty przechodzi jeden token, "dogs". Kładzie się wzdłuż krótkiego boku `W1`, rozciąga się na całą płytę i wyrasta na niej cały las słupków. To 768 liczb tokena pomnożonych przez wagi, które leżą pod nimi.

Kiedyś wyobrażałem sobie neuron jako kulkę z drucikami. W rzeczywistości to mała funkcja, a tutaj jeden rząd słupków w poprzek płyty. Neuron bierze wszystkie 768 liczb tokena, mnoży każdą przez swoją wagę, sumuje i jakby pyta „czy jest tu to, czego szukam?”. W odpowiedzi wychodzi jedna liczba. Takich rzędów jest 3072, po jednym na neuron, i z całego lasu zostaje cienka linia z 3072 odpowiedzi.

O tym, czy neuron się zapali, czy będzie milczał, decyduje jeszcze jedna funkcja, **GELU**. W animacji jej próg zaznacza czerwona linia. Kto wzniósł się ponad zero, zapala się, pozostali gasną. Dużą liczbę dodatnią przepuszcza prawie bez zmian, a ujemną zamienia prawie w zero. Elektronik rozpozna tu diodę. W jedną stronę przewodzi, w drugą nie, tylko zamiast ostrego progu ma łagodne zagięcie. Na obrazku poniżej to zielona krzywa między dwiema mapami.

Wydaje się drobiazgiem, ale bez niej cały zielony pokój straciłby sens. Jego dwie macierze, `W1` i `W2`, można by z góry pomnożyć i zastąpić jedną, a 3072 neurony niczego by nie dodały. A z nią każdy token zapala swoje neurony.

![Neurony tokena dogs](img/pl/6-mlp.png)

Na górze jest jeden neuron w zbliżeniu. Zielone słupki ciągną jego sumę w górę, błękitne w dół, a granatowa linia pokazuje, jak ta suma rośnie. Szara płaszczyzna to zero. Temu neuronowi wyszło 0,75, więc się zapalił.

Na dole są wszystkie 3072 neurony tokena "dogs", po lewej przed GELU, po prawej po nim. Prawie wszystko zgasło, zostało 21%. Przypomina to miasto nocą, w którym większość okien jest ciemna i tylko w niektórych ktoś jeszcze nie śpi. Dla innego tokena zapaliłyby się inne okna.

Po co druga płyta? Każdy neuron ma swoje wagi w obu. **Kolumna w `W1` to to, czego neuron szuka w tokenie. Wiersz w `W2` to to, co do niego dopisuje, jeśli się zapalił.** Im jaśniej świeci, tym mocniej pisze, a zgaszone prawie milczą. Dlatego w animacji na `W2` wyrastają tylko rzędy świecących neuronów. Potem wszystkie się sumują i z 3072 liczb znowu robi się 768.

To poprawka dla "dogs". Tokeny "I" i "like" przechodzą tę samą drogę, każdy osobno. Trzy poprawki razem nazywają się `Z`, każda kładzie się na swój token i dodaje się do `X`. Właśnie dodaje. Żaden pokój nie wymazuje tego, co zapisano wcześniej, tylko dopisuje coś od siebie. Dla mnie wygląda to jak wspólna magistrala, na której wiszą dwa urządzenia. Każde odczytało, policzyło i dodało swoją poprawkę.

Spojrzeć na innych, pomyśleć samemu. I tak dwanaście razy.

Animacje pokazują, co dzieje się z macierzami, ale ukrywają szczegóły i matematykę. Skąd bierze się każda liczba i co się przez co mnoży, można prześledzić krok po kroku na [slajdach, które przygotowaliśmy](https://justgaberil.github.io/inside-gpt/slides/?lang=pl). Są tam te same trzy słowa, wzory i trochę kodu. Można je przewijać także na telefonie.

## Na samej górze

![Jak ostatni wiersz staje się tokenem](img/pl/7-output.png)

Winda dojechała. Z całej macierzy potrzebujemy tylko ostatniego wiersza. Model porównuje go z każdym z 50 257 tokenów swojego słownika i rozdaje im prawdopodobieństwa.

Przecinek dostał 20,1%, kropka 18,2%.

Zatrzymaj się na chwilę przy tych liczbach. Model nie zna odpowiedzi. Waha się prawie po równo między „myśl trwa dalej” a „myśl się skończyła”. Kiedy czytasz pewny siebie tekst napisany przez AI, za każdym jego słowem stoi właśnie taka tabelka z procentami.

Wzięliśmy przecinek, najbardziej prawdopodobną opcję. Na obrazkach nowy token jest koralowy. Dopisuje się do tekstu i wszystko zaczyna się od początku, teraz już z czterema wierszami.

<img src="img/pl/8-generation.gif" alt="Model pisze token po tokenie" width="100%">

Osiem razy winda przejechała z dołu na górę. Osiem razy model przeczytał cały tekst tak, jakby widział go po raz pierwszy, i dodał jeden mały kawałek. I oto, co wyszło.

> I like dogs, but I don't like cats.

Nie prosiłem go, żeby mówił o kotach. Tego zdania nie było w żadnej linijce naszego kodu. Wzniosło się przez tort, po jednym tokenie naraz.

A jeśli tak jak mnie łatwiej ci czytać kod, oto cała ta droga w języku podobnym do C.

```c
// Tokeny zamieniają się w liczby, X to n x 768
for (int i = 0; i < n; i++)
{
    X[i] = E[ids[i]] + P[i];                  // co to za token + gdzie stoi
}                                             // E[40] + P[0], E[588] + P[1], E[6844] + P[2]

for (int layer = 0; layer < 12; layer++)
{
    // Niebieski pokój, w którym poświęca się uwagę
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

Całe porównanie ze słownikiem kryje się w `dot`. Mnoży parami 768 liczb jednej tablicy przez 768 liczb drugiej i sumuje wyniki. Embedowiec rozpozna w tym MAC, na którym opierają się filtry cyfrowe. Im lepiej obie tablice do siebie pasują, tym większa suma. I tak 50 257 razy, po razie na każdy token słownika. Dokładnie tak samo w niebieskim pokoju tokeny porównywały swoje `Q` z cudzymi `K`.

Procentów jeszcze tu nie ma, są tylko oceny. Przecinek ma -93,3, kropka -93,4. W prawdopodobieństwa zamienia je `softmax`. Liczy funkcję wykładniczą z każdej oceny, więc wszystkie liczby stają się dodatnie. Potem dzieli każdą przez ich wspólną sumę i razem dają 100%. Tak różnica jednej dziesiątej stała się różnicą między 20,1% a 18,2%.

## Co z tego wyniosłem

Najważniejsze, co zrozumiałem, to nie liczby, a nawet nie wzory czy kod. To granice wyobraźni.

W przestrzeń o 768 wymiarach nie da się zajrzeć, nie można jej sobie wyobrazić ani narysować. Oko przywykło do trzech, fizyka nauczyła nas czterech, a wektory i tensory żyją tam, gdzie są ich setki i tysiące. Wzoru można się nauczyć, można mu zaufać, ale zobaczyć się go nie da. Spróbowaliśmy więc przełożyć go na język, który człowiek rozumie, zanim jeszcze nauczy się czytać. Na język koloru, kształtu i ruchu. Tak wektory stały się klockami, macierze płytami, a płyty ułożyły się w warstwy i piętra. Klocek kładzie się na płycie, a ona daje mu nowy, dłuższy bok. Bok o długości 64 liczb znika i zostaje tylko tabelka, kto na kogo patrzy. Kolor stał się pamięcią o tym, przez co przeszły liczby. Macierz wag oddaje swoją farbę, klocki wchłaniają ją z płyty jak gąbka i zabierają ze sobą. Tam, gdzie nie ma wag, nowa farba nie ma skąd się wziąć. Można ją tylko wymieszać, dodać albo zgasić. A cały nasz klocek, macierz `X`, wychodzi z niebieskiego pokoju odrobinę bardziej niebieski, z zielonego odrobinę bardziej zielony, i pod tymi warstwami wciąż widać, gdzie było "I". Nic nie zostało wymazane, wszystko zostało dopisane.

Oczywiście kolory wymyśliliśmy sami. W samych liczbach nie ma ani błękitu, ani różu. Ale przecież wzory też wymyślili ludzie, i też po to, żeby dostrzec niewidzialne. Może zrozumieć coś to właśnie znaleźć przestrzeń, w której staje się to widoczne.

I jeszcze jedno wiem teraz na pewno. Nie da się starannie narysować czegoś, czego się nie rozumie. Dlatego kiedy szukaliśmy kształtu i koloru dla matematyki, ona po trochu stawała się moja.

Teraz, kiedy piszę zapytanie do jakiegoś modelu, widzę ten tort. Widzę, jak moje słowa zamieniają się w wektory, zbierają się w macierz, układają się klockami na szarej podstawie i jadą w górę, mieszając się na każdym piętrze według logiki, którą wyznaczyła matematyka. Rozumiem, dlaczego w zapytaniu ważne jest każde słowo, kolejność słów, a nawet mój nastrój, kiedy pytam albo odpowiadam. Wszystko to trafi do tego samego pokoju, inni będą na to patrzeć i każda więź może się wzmocnić albo doprowadzić do czegoś nowego.

Magii jest mniej, a zachwytu więcej. W środku jest tylko matematyka. Mnożenia, dodawania, jeden prosty przełącznik i kilka filtrów. I to wystarczy, żeby po "I like dogs" przypomnieć sobie o kotach. Albo żeby na pytanie o sens życia znaleźć odpowiedź.

A jeśli teraz i ty widzisz ten tort, to znaczy, że nam się udało.

---

*Chcesz spróbować? W [src/gpt2.py](src/gpt2.py) jest cały model i możesz dać mu swoje trzy słowa. Jak go uruchomić, opisuje [README](README.md) (po angielsku).*

*Wszystkie liczby pochodzą z prawdziwego GPT-2 small. Pokoje i miasto nocą wymyśliliśmy, żeby łatwiej było te liczby zobaczyć.*
