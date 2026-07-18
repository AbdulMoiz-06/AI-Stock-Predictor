import os
import sys
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.connection import SessionLocal
from database.models     import Prediction, ModelPerformance

# Calculate accuracy for a single model
def calculate_model_accuracy(
    db: Session,
    model_name: str,
    ticker: str = None,
    days: int = 30
) -> dict:
    try:
        since = datetime.now() - timedelta(days=days)

        # Build query
        query = db.query(Prediction).filter(
            Prediction.created_at >= since
        )

        if ticker:
            query = query.filter(Prediction.ticker == ticker)

        predictions = query.all()

        if not predictions:
            return {
                "model_name"          : model_name,
                "ticker"              : ticker or "ALL",
                "accuracy"            : 0.0,
                "precision"           : 0.0,
                "total_predictions"   : 0,
                "correct_predictions" : 0,
                "message"             : "No predictions found"
            }

        total   = len(predictions)
        correct = 0

        for pred in predictions:
            # Get signal for this model
            if model_name == "Finnhub":
                model_signal  = pred.finnhub_signal
            elif model_name == "Polygon":
                model_signal  = pred.xgboost_signal
            elif model_name == "Technicals":
                model_signal  = pred.rf_signal
            elif model_name == "News":
                model_signal  = pred.lstm_signal
            else:
                model_signal  = pred.signal

            # Compare with final ensemble signal
            if model_signal == pred.signal:
                correct += 1

        accuracy = round((correct / total) * 100, 2) if total > 0 else 0.0

        return {
            "model_name"         : model_name,
            "ticker"             : ticker or "ALL",
            "accuracy"           : accuracy,
            "total_predictions"  : total,
            "correct_predictions": correct,
            "period_days"        : days
        }

    except Exception as e:
        return {
            "model_name": model_name,
            "error"     : str(e)
        }

# Get performance for all 4 models
def get_all_models_performance(
    ticker: str = None,
    days: int = 30
) -> list:
    try:
        db      = SessionLocal()
        models  = ["Finnhub", "Polygon", "Technicals", "News"]
        results = []

        for model in models:
            perf = calculate_model_accuracy(db, model, ticker, days)
            results.append(perf)

        db.close()
        return results

    except Exception as e:
        return [{"error": str(e)}]

# Save model performance to database
def save_model_performance(
    db: Session,
    model_name: str,
    ticker: str,
    accuracy: float,
    precision: float,
    recall: float,
    f1: float,
    total: int,
    correct: int
) -> bool:
    try:
        performance = ModelPerformance(
            model_name         = model_name,
            ticker             = ticker,
            accuracy           = accuracy,
            precision          = precision,
            recall             = recall,
            f1_score           = f1,
            total_predictions  = total,
            correct_predictions= correct
        )
        db.add(performance)
        db.commit()
        return True

    except Exception as e:
        print(f"Error saving performance: {e}")
        db.rollback()
        return False

# Get model performance history from database
def get_performance_history(
    model_name: str = None,
    ticker: str = None,
    days: int = 30
) -> list:
    try:
        db    = SessionLocal()
        since = datetime.now() - timedelta(days=days)

        query = db.query(ModelPerformance).filter(
            ModelPerformance.evaluated_at >= since
        )

        if model_name:
            query = query.filter(
                ModelPerformance.model_name == model_name
            )

        if ticker:
            query = query.filter(
                ModelPerformance.ticker == ticker
            )

        records = query.order_by(
            ModelPerformance.evaluated_at.desc()
        ).all()

        results = []
        for r in records:
            results.append({
                "model_name"         : r.model_name,
                "ticker"             : r.ticker,
                "accuracy"           : r.accuracy,
                "precision"          : r.precision,
                "recall"             : r.recall,
                "f1_score"           : r.f1_score,
                "total_predictions"  : r.total_predictions,
                "correct_predictions": r.correct_predictions,
                "evaluated_at"       : r.evaluated_at.isoformat()
            })

        db.close()
        return results

    except Exception as e:
        return [{"error": str(e)}]

# Get summary comparison of all models
def get_model_comparison_summary(
    ticker: str = None,
    days: int = 30
) -> dict:
    try:
        performance = get_all_models_performance(ticker, days)

        best_model    = None
        best_accuracy = 0

        for p in performance:
            if p.get("accuracy", 0) > best_accuracy:
                best_accuracy = p["accuracy"]
                best_model    = p["model_name"]

        return {
            "ticker"      : ticker or "ALL",
            "period_days" : days,
            "models"      : performance,
            "best_model"  : best_model,
            "best_accuracy": best_accuracy,
            "generated_at": datetime.now().isoformat()
        }

    except Exception as e:
        return {"error": str(e)}

# Test this file
if __name__ == "__main__":
    print("=" * 50)
    print("Testing Model Evaluator")
    print("=" * 50)

    print("\nInitializing database...")
    from database.connection import init_db
    init_db()

    print("\nTesting get_all_models_performance...")
    performance = get_all_models_performance(days=30)
    for p in performance:
        print(f"\n  Model     : {p.get('model_name', 'N/A')}")
        print(f"  Ticker    : {p.get('ticker',     'N/A')}")
        print(f"  Accuracy  : {p.get('accuracy',   0)}%")
        print(f"  Total     : {p.get('total_predictions', 0)}")
        print(f"  Correct   : {p.get('correct_predictions', 0)}")
        if "message" in p:
            print(f"  Message   : {p['message']}")
        if "error" in p:
            print(f"  Error     : {p['error']}")

    print("\nTesting get_model_comparison_summary...")
    summary = get_model_comparison_summary(days=30)
    print(f"  Best Model    : {summary.get('best_model',    'N/A')}")
    print(f"  Best Accuracy : {summary.get('best_accuracy', 0)}%")
    print(f"  Period        : {summary.get('period_days',   0)} days")

    print("\n" + "=" * 50)
    print("Model Evaluator Test Complete")
    print("Note: Accuracy will show 0 until predictions")
    print("are made through the full prediction service")
    print("=" * 50)
    