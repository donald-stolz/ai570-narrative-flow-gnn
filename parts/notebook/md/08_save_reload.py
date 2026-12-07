# Save the GNN chosen on CV with its weights, reload it, and check it reproduces the test predictions.
MODEL_PATH = Path("narrative_flow_gnn.keras")
gnn_cfg = {"model": best_gnn, "config": best_cfg[best_gnn]["config"], "edges": best_cfg[best_gnn]["edges"][0],
           "sim_threshold": best_cfg[best_gnn]["edges"][1], "grades": GRADES,
           "count_scaler": {k: v.tolist() for k, v in COUNT_SCALER.items()}}   # the demo applies the same scaling
final_models[best_gnn].save(MODEL_PATH)
Path("narrative_flow_gnn_config.json").write_text(json.dumps(gnn_cfg, indent=1))
reloaded = keras.models.load_model(MODEL_PATH)
p_reload = reloaded.predict(graph_inputs(test_idx, A_BY_EDGES[best_cfg[best_gnn]["edges"]], X_final), verbose=0)
assert np.allclose(p_reload, test_probs[best_gnn], atol=1e-4)  # GPU TF32 matmuls can differ slightly
print(f"Saved {MODEL_PATH} ({MODEL_PATH.stat().st_size / 1e6:.2f} MB):",
      {k: v for k, v in gnn_cfg.items() if k != "count_scaler"}, "+ count_scaler")
print("Reloaded model reproduces the test predictions.")
