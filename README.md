# Robot Control Interface (ROS2)

## Opis projektu
`robot_interface` to pakiet ROS2 napisany w języku Python, służący do sterowania robotem mobilnym (**FossBot** – rzeczywistym lub w symulacji) oraz monitorowania jego parametrów ruchu w czasie rzeczywistym.

Projekt realizuje następujące funkcjonalności:
* **Interfejs sterowania (GUI):** graficzne okno OpenCV pozwalające na sterowanie kierunkiem jazdy robota za pomocą kliknięć myszą.
* **Dashboard czasu rzeczywistego:** aplikacja w Matplotlib wizualizująca dwa sygnały robota – wykres prędkości liniowej oraz dynamiczny licznik przejechanej pozycji.
* **Automatyzacja uruchamiania (Launch file):** skrypt uruchamiający jednocześnie wszystkie węzły pakietu wraz z konfiguracją ich parametrów.

---

## Autorzy
* Samuel Samsel
* Jakub Sarna

---

## Architektura systemu i opis węzłów

Pakiet składa się z dwóch niezależnych węzłów ROS2 komunikujących się za pomocą topiku `/cmd_vel` (typ wiadomości: `geometry_msgs/msg/Twist`).

### 1. `click_controller` (Sterowanie robotem)
Węzeł tworzy okno graficzne (OpenCV) o wymiarach 400×400 pikseli podzielone poziomą linią na dwie strefy:
* **Kliknięcie powyżej środka (strefa „DO PRZODU”):** publikuje dodatnią prędkość liniową (`linear.x = +robot_speed`) na topik `/cmd_vel`.
* **Kliknięcie poniżej środka (strefa „DO TYŁU”):** publikuje ujemną prędkość liniową (`linear.x = -robot_speed`) na topik `/cmd_vel`.
* **Wyjście:** naciśnięcie klawisza `q` zamyka okno i kończy pracę węzła.

### 2. `dashboard_node` (Dashboard i wizualizacja)
Węzeł subskrybuje topik `/cmd_vel` i wyświetla w czasie rzeczywistym dwa panele:
* **Wykres prędkości liniowej (m/s):** liniowy wykres historii ostatnich wartości prędkości `linear.x`.
* **Licznik pozycji (m):** estymuje i wyświetla bieżące położenie robota na podstawie całkowania prędkości w czasie ($\text{pozycja} = \text{pozycja} + v \cdot \Delta t$). Kolor i etykieta statusu zmieniają się dynamicznie w zależności od kierunku ruchu (zielony – jazda do przodu, czerwony – jazda do tyłu, szary – stop).

### 3. Parametry węzłów (`project_launch.py`)
Plik `launch/project_launch.py` uruchamia oba węzły równocześnie i nadpisuje ich domyślne parametry:

| Węzeł | Parametr | Wartość domyślna | Wartość w pliku launch | Opis |
| :--- | :--- | :---: | :---: | :--- |
| `click_controller` | `robot_speed` | `0.2` | `0.8` | Prędkość liniowa robota w m/s |
| `dashboard_node` | `history_length` | `50` | `100` | Liczba ostatnich próbek wyświetlanych na wykresie |

---

## Struktura projektu 

```text
robot_interface/
├── launch/
│   └── project_launch.py          # Plik launch uruchamiający wszystkie węzły i parametry
├── resource/
│   └── robot_interface
├── robot_interface/
│   ├── __init__.py
│   ├── click_controller.py        # Węzeł GUI do sterowania robotem (OpenCV)
│   └── dashboard_node.py          # Węzeł dashboardu (wykres prędkości + licznik pozycji)
├── package.xml                    # Metadane i zależności pakietu ROS2
├── setup.cfg
├── setup.py                       # Konfiguracja instalacji i punktów wejścia (entry_points)
└── README.md                      # Dokumentacja projektu

```

---

## Instalacja i uruchomienie w symulacji (Gazebo)

Poniższa instrukcja zakłada uruchomienie projektu od zera na systemie Ubuntu z zainstalowanym ROS2 oraz symulatorem Gazebo.

### 1. Instalacja wymaganych zależności
Otwórz terminal (`Ctrl + Alt + T`) i zainstaluj `git` oraz wymagane biblioteki Pythona:

```bash
sudo apt update && sudo apt install -y git python3-opencv python3-matplotlib python3-numpy
```

### 2. Pobranie repozytorium i zbudowanie pakietu
W tym samym terminalu utwórz przestrzeń roboczą ROS2, sklonuj repozytorium i zbuduj paczkę `robot_interface`:

```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
git clone [https://github.com/Samii1234567/robot_interface.git](https://github.com/Samii1234567/robot_interface.git)
cd ~/ros2_ws
colcon build --packages-select robot_interface
```

Po zakończeniu budowania w terminalu powinien pojawić się komunikat `Summary: 1 package finished`.

### 3. Uruchomienie symulacji robota w Gazebo (Terminal 1)
Uruchom symulację robota FossBot (nie zamykaj tego terminala — będzie działał w tle):

```bash
ros2 launch fossbot_sim simulation.launch.py
```

> **Wskazówka:** Jeśli na danym komputerze paczka symulatora ma inną nazwę, sprawdź ją komendą:
> ```bash
> ros2 pkg list | grep -i fossbot
> ```

Poczekaj, aż otworzy się okno Gazebo z załadowanym modelem robota.

### 4. Uruchomienie interfejsu sterowania i dashboardu (Terminal 2)
Otwórz **drugie okno terminala** (`Ctrl + Alt + T`), załaduj środowisko zbudowanej paczki i uruchom plik launch:

```bash
source ~/ros2_ws/install/setup.bash
ros2 launch robot_interface project_launch.py
```

Po chwili otworzą się dwa okna:
* **Sterowanie Robotem** – czarne okno ze strefami `DO PRZODU` (góra) i `DO TYLU` (dół).
* **Dashboard Robota** – okno z wykresem prędkości liniowej oraz licznikiem pozycji.

### 5. Sterowanie i zamykanie
* **Sterowanie:** Klikaj lewym przyciskiem myszy powyżej linii środkowej w oknie sterowania, aby jechać do przodu, lub poniżej, aby jechać do tyłu. Robot w Gazebo zacznie się poruszać, a dashboard będzie aktualizował odczyty na żywo.
* **Zamykanie:** Kliknij w okno sterowania i wciśnij klawisz `q`, a następnie zamknij procesy w obu terminalach skrótem `Ctrl + C`.
* **Rozwiązywanie problemów:** Jeśli wykres na dashboardzie reaguje, ale robot w Gazebo stoi w miejscu, sprawdź komendą `ros2 topic list`, czy symulator nasłuchuje dokładnie na topiku `/cmd_vel`.
