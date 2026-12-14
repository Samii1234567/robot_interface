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

## Instalacja i uruchomienie w symulacji (FOSSBotEduSim / Gazebo)

Poniższa instrukcja pokazuje krok po kroku, jak uruchomić projekt razem z symulatorem **FOSSBotEduSim** w środowisku Docker używanym w laboratorium.

### 1. Pobranie i uruchomienie kontenera FOSSBotEduSim (Terminal 1 – host)
Jeśli na komputerze nie ma jeszcze symulatora `FOSSBotEduSim`, sklonuj jego repozytorium i zbuduj obraz Dockera (pierwsze budowanie trwa zazwyczaj 15–25 minut):

```bash
git clone [https://github.com/LRMPUT/FOSSBotEduSim.git](https://github.com/LRMPUT/FOSSBotEduSim.git)
cd FOSSBotEduSim
bash build_image.sh
```

*(Jeśli repozytorium i obraz `ros2_fossbot_edu` są już na komputerze, przejdź od razu do katalogu `FOSSBotEduSim` i pomiń `build_image.sh`).*

Następnie uruchom kontener:

```bash
bash start_container.sh
```

> **Uwaga:** Na komputerze bez karty NVIDIA (lub bez `nvidia-container-toolkit`) użyj zamiast tego:
> ```bash
> bash start_container_no_gpus.sh
> ```

### 2. Pobranie projektu i zbudowanie pakietu (Terminal 1 – wewnątrz kontenera)
Wewnątrz otwartej powłoki kontenera (domyślnie w `/fossbot_ros2/ws_fossbot`) sklonuj repozytorium do katalogu `src`, doinstaluj brakujące biblioteki Pythona i zbuduj pakiet `robot_interface`:

```bash
cd /fossbot_ros2/ws_fossbot/src
git clone [https://github.com/Samii1234567/robot_interface.git](https://github.com/Samii1234567/robot_interface.git)

# Instalacja zależności Pythona (jeśli nie są jeszcze obecne w kontenerze)
sudo apt update && sudo apt install -y python3-opencv python3-matplotlib python3-numpy

# Budowanie pakietu
cd /fossbot_ros2/ws_fossbot
colcon build --packages-select robot_interface
source install/setup.bash
```

Po zakończeniu budowania w terminalu powinien pojawić się komunikat `Summary: 1 package finished`.

### 3. Uruchomienie symulacji FOSSBota w Gazebo (Terminal 1 – wewnątrz kontenera)
W tym samym terminalu uruchom symulację robota (nie zamykaj tego okna — będzie działało w tle):

```bash
ros2 launch fossbot_educational_description single.launch.py world:=simple_shapes.sdf
```

Po chwili otworzą się okna **Gazebo** (z robotem FOSSBot) oraz **RViz2**.

### 4. Uruchomienie interfejsu sterowania i dashboardu (Terminal 2)
Otwórz **nowy terminal na komputerze (hoście)** (`Ctrl + Alt + T`), podepnij się do działającego kontenera i uruchom nasz plik launch:

```bash
docker exec -it ros2_fossbot_edu bash
```

Wewnątrz nowej powłoki kontenera wpisz:

```bash
source /fossbot_ros2/ws_fossbot/install/setup.bash
ros2 launch robot_interface project_launch.py
```

Otworzą się dwa okna:
* **Sterowanie Robotem** – czarne okno ze strefami `DO PRZODU` (góra) i `DO TYLU` (dół), publikujące komendy na topik `/cmd_vel`.
* **Dashboard Robota** – okno z wykresem prędkości liniowej oraz licznikiem pozycji na żywo.

### 5. Sterowanie i zamykanie
* **Sterowanie:** Klikaj lewym przyciskiem myszy powyżej linii środkowej w oknie sterowania, aby jechać do przodu, lub poniżej, aby jechać do tyłu. Robot w Gazebo zacznie się poruszać, a dashboard będzie aktualizował wykres i licznik pozycji w czasie rzeczywistym.
* **Zamykanie:** Kliknij w okno sterowania i wciśnij klawisz `q`, a następnie zamknij procesy w obu terminalach skrótem `Ctrl + C`.
