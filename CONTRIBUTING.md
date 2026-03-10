# Contributing

Contributions are welcome! Here's how to get started:

## Setup

```bash
git clone https://github.com/your-username/RestaurantRecommenderSystem.git
cd RestaurantRecommenderSystem
pip install -r requirements.txt
```

## How to Contribute

1. Fork the repository
2. Create a new branch: `git checkout -b feature/your-feature`
3. Make your changes
4. Test that everything still runs: `python app.py` and `python gui.py`
5. Commit: `git commit -m "Add: your feature description"`
6. Push and open a Pull Request

## Ideas for Contributions

- Add more restaurants to `data/dataset.py`
- Improve the similarity algorithm in `core/cf_engine.py`
- Add Matrix Factorization (SVD) as an alternative CF method
- Add a Flask REST API layer
- Improve the GUI with more charts or visualizations
