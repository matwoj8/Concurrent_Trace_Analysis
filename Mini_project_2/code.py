import igraph as ig

# Funkcja zależności: wylicza zależności (D) i niezależności (I) między transakcjami
def dependence(transactions):
    n = len(transactions)
    D = []  # Lista zależności
    I = []  # Lista niezależności
    for i in range(n):
        trans_1 = transactions[i]
        # Dodajemy zależność elementu samego ze sobą
        D.append((trans_1[1], trans_1[1]))
        for j in range(i+1, n):
            trans_2 = transactions[j]
            tmp1 = trans_1[4]  # Pobranie piątego znaku z transakcji 1
            tmp2 = trans_2[4]  # Pobranie piątego znaku z transakcji 2
            # Jeśli tmp1 w pozostałych elementach transakcji 2 lub odwrotnie
            if tmp1 in trans_2[5:] or tmp2 in trans_1[5:]:
                # Dodajemy zależności w obie strony
                D.append((trans_1[1], trans_2[1]))
                D.append((trans_2[1], trans_1[1]))
            else:
                # Jeśli brak zależności, dodajemy do listy niezależności
                I.append((trans_1[1], trans_2[1]))
                I.append((trans_2[1], trans_1[1]))
    return D, I

# Funkcja generująca graf skierowany na podstawie słowa w i listy zależności D
def graph(w, D):
    n = len(w)
    g = ig.Graph(directed=True)  # Tworzymy pusty graf skierowany
    g.add_vertices(n)  # Dodajemy n wierzchołków

    # Dodajemy krawędzie tylko jeśli istnieje zależność i nie ma już ścieżki między wierzchołkami
    for i in range(1, n):
        for j in range(i - 1, -1, -1):
            if (w[i], w[j]) in D and not g.get_all_simple_paths(j, i):
                g.add_edge(j, i)
    return g

# Funkcja tworząca ślad (Foata normal form) słowa w na podstawie grafu zależności g
def trace(g, w):
    n = len(w)
    levels = [0] * n   # poziom każdej pozycji w słowie (liczone od 1)

    # Wyznaczamy poziomy dla kolejnych liter
    for i in range(n):
        max_dep_level = 0

        # Szukamy wszystkich wcześniejszych j < i,
        # które są zależne od i (czyli jest krawędź j -> i)
        for j in range(i):
            if g.are_adjacent(j, i):
                # poziom litery i musi być > poziomu j
                max_dep_level = max(max_dep_level, levels[j])

        # poziom bieżącej litery to 1 + maksymalny poziom zależnych
        levels[i] = max_dep_level + 1

    # Grupowanie liter w poziomy (klasy Foaty)
    max_level = max(levels)
    foata = [[] for _ in range(max_level)]

    for i in range(n):
        foata[levels[i] - 1].append(w[i])

    return foata


# Funkcja generująca plik grafu w formacie DOT (Graphviz)
def generate_graph(g, w, filename):
    with open(filename, "w", encoding="utf-8") as f:
        f.write("digraph g {\n")  # Nagłówek DOT
        # Wierzchołki z etykietami
        for i, label in enumerate(w, start=1):
            f.write(f" {i} [label = {label}]\n")
        # Krawędzie grafu
        for edge in g.es:
            source = edge.source + 1  # igraph numeruje od 0
            target = edge.target + 1
            f.write(f" {source} -> {target}\n")
        f.write("}\n")  # Zakończenie pliku DOT
    print(f"Graf zapisany w formacie DOT jako: {filename}")

# Funkcja główna programu
def main(filename1, filename2):
    # Wczytanie danych z pliku
    with open(filename1, "r", encoding="utf-8") as data:
        lines = data.readlines()
    n = len(lines)

    # Odczyt transakcji i słowa
    transactions = lines[: n - 2]  # Wszystkie linie oprócz ostatnich dwóch to transakcje
    word = lines[n - 1]  # Ostatnia linia to słowo
    word = word[4:]  # Usunięcie pierwszych 4 znaków (np. "w = ")

    # Obliczenie zależności i niezależności
    D, I = dependence(transactions)
    # Utworzenie grafu na podstawie słowa i zależności
    g = graph(word, D)
    # Wyznaczenie poziomów (FNF)
    levels = trace(g, word)
    # Zapis grafu w formacie DOT
    generate_graph(g, word, filename2)

    # Wypisanie zależności i niezależności w czytelnym formacie
    print("D = {" + ", ".join(f"({x[0]}, {x[1]})" for x in D) + "}")
    print("I = {" + ", ".join(f"({x[0]}, {x[1]})" for x in I) + "}")
    # FNF |w| w formacie (sklejonych podlist)
    print("FNF(|w|) =", "".join("(" + "".join(y for y in sublist) + ")" for sublist in levels))

# Wywołanie programu dla dwóch plików wejściowych
if __name__ == "__main__":
    # main('example1', 'graph1')
    main('example2', 'graph2')
