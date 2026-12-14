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

## Instalacja

1. Sklonuj repozytorium do katalogu `src` swojego workspace'u ROS2:
   ```bash
   cd ~/ros2_ws/src
   git clone https://github.com/Samii1234567/robot_interface.git
   ```

2. Zbuduj pakiet i odśwież środowisko:
   ```bash
   cd ~/ros2_ws
   colcon build --packages-select robot_interface
   source install/setup.bash
   ```

## Uruchomienie

1. Uruchom sterownik robota FossBot (lub jego symulację) w pierwszym terminalu.
2. W drugim terminalu załaduj środowisko i uruchom interfejs sterowania wraz z dashboardem:

```bash
source ~/ros2_ws/install/setup.bash
ros2 launch robot_interface project_launch.py
