import { useEffect, useState } from "react";
import { getPredictionHistory } from "../utils/apiPrediction";

interface HistoryItem {
  attendance: number;
  predicted_score: number;
  grade: string;
  risk_level: string;
}

export default function History() {
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    const loadHistory = async () => {
      try {
        const data = await getPredictionHistory();

        if (data && data.predictions) {
          setHistory(data.predictions);
        }
      } catch (error) {
        console.error("Error loading history:", error);
      } finally {
        setLoading(false);
      }
    };

    loadHistory();
  }, []);

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-4">
        Prediction History
      </h1>

      {loading && <p>Loading...</p>}

      {!loading && history.length === 0 && (
        <p>No prediction history found.</p>
      )}

      {!loading &&
        history.map((item, index) => (
          <div
            key={index}
            className="border rounded-lg p-4 mb-4 shadow-sm"
          >
            <p>Attendance: {item.attendance}</p>
            <p>
              Predicted Score: {item.predicted_score}
            </p>
            <p>Grade: {item.grade}</p>
            <p>Risk Level: {item.risk_level}</p>
          </div>
        ))}
    </div>
  );
}