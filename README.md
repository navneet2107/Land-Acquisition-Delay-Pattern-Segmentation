# Land Acquisition Delay Pattern Segmentation (LACPS)

An interactive machine learning project that explores patterns and factors associated with delays in land acquisition using clustering techniques.

## Project Overview

LACPS analyzes simulated land acquisition records to identify groups of acquisition cases with similar characteristics and delay patterns.

## Key Features

- K-Means clustering with multiple cluster configurations.
- Hierarchical clustering analysis.
- PCA-based 2D and 3D data visualization.
- Euclidean and Manhattan distance comparison.
- Cluster evaluation using Silhouette Score, Davies-Bouldin Index and Calinski-Harabasz Index.
- Interactive dashboard for cluster profiles, metrics and analysis.
- Data preprocessing, missing-value imputation and feature scaling.

## Technologies Used

**Frontend:** React.js, Vite, JavaScript, Recharts, Three.js, Framer Motion

**Backend:** Python, FastAPI, Uvicorn

**Machine Learning:** Scikit-learn, K-Means, Agglomerative Clustering, PCA, SciPy

**Data Processing:** Pandas, NumPy

## Dataset

The project generates a synthetic dataset of 2,000 land acquisition records using Python. The generated records simulate land acquisition characteristics and delay-related factors.

**Note:** The dataset is synthetic and is not an official government dataset or verified DILRMP record collection.

## Project Structure

- `backend/` – FastAPI application and machine learning pipeline.
- `frontend/` – React and Vite dashboard.
- `index.html` – Root HTML entry file.
- `run_backend.bat` – Backend startup script.
- `run_frontend.bat` – Frontend startup script.

## How to Run

### Backend

1. Open a terminal inside the project folder.
2. Navigate to the backend directory.
3. Install dependencies:

   `pip install -r requirements.txt`

4. Start the backend using:

   `python main.py`

### Frontend

1. Open another terminal.
2. Navigate to the frontend directory.
3. Install dependencies:

   `npm install`

4. Start the development server:

   `npm run dev`

## Project Type

Machine Learning | Unsupervised Learning | Full-Stack Web Application

## Author

Navneet Singh