# 3D Geometry & Rotational Matrices in Aerospace Navigation

A Python simulation for our project. Move Roll (φ), Pitch (θ) and Yaw (ψ).
Python builds Rx, Ry and Rz, multiplies them as **R = Rz·Rx·Ry** (the same order
as our gimbal: Yaw outer, Roll middle, Pitch inner) and calculates **V′ = R·V**.
It also shows the new position **P′ = P + d·V′** and why the order of rotation matters.

## Files
| File | What it does |
|---|---|
| `navigation_math.py` | All the maths (NumPy). Can also run alone in the terminal. |
| `app.py` | Flask website that sends the angles to the maths and returns the answers |
| `templates/index.html` | The page: sliders, 3D gimbal, matrices |
| `static/` | three.js for the 3D view (included, so it works without internet on the laptop) |
| `make_qr.py` | Makes a printable QR code for your website link |
| `requirements.txt`, `render.yaml` | For putting it online on Render |

## A. Run it on the laptop
```
pip install -r requirements.txt
python app.py
```
Open http://localhost:5000.
Phones on the **same Wi-Fi** can open the second link it prints (`http://192.168.x.x:5000`).

No-website backup: `python navigation_math.py` asks for the angles in the terminal.

## B. Put it online so anyone can scan the QR code (free, Render)
1. Create a new GitHub repository and upload **all** these files and folders, keeping the same structure.
2. On https://render.com choose **New → Web Service** and pick the repository.
3. Settings: Runtime **Python 3**. Build command `pip install -r requirements.txt`. Start command `gunicorn app:app`. Instance **Free**.
4. Click **Deploy**. You get a link like `https://aerospace-navigation.onrender.com`.
5. Make the QR code:
   ```
   python make_qr.py https://aerospace-navigation.onrender.com
   ```
   Print `qr_code.png` and put it next to the model.

**Exhibition tip:** the free Render plan goes to sleep after about 15 minutes with no visitors,
and the first visitor then waits about a minute. Open the link yourself a few minutes
before judging starts, and the page will say "Waking up…" while it loads.

## Check values (from our script)
* Yaw 90°: V = [1,0,0] becomes V′ = [0,1,0]
* A(0,0,0) to B(1000,0,−100): pitch 5.71°, distance 1004.99 m gives P′ = (1000, 0, −100)
