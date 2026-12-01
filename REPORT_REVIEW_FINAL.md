# REPORT_REVIEW_FINAL.md — Hồ sơ rà soát lần cuối báo cáo TechWiseAI

- **Báo cáo nguồn LaTeX:** `/home/songnd/Desktop/Bao_cao_do_an_tot_nghiep/bao_cao_Nguyen_Dinh_Song.tex`
- **Báo cáo PDF hoàn chỉnh:** `/home/songnd/Desktop/Bao_cao_do_an_tot_nghiep/bao_cao_Nguyen_Dinh_Song_FINAL.pdf` (65 trang, 0 lỗi biên dịch, 0 `Overfull \hbox` bảng)
- **Bản sao lưu gốc:** `/home/songnd/Desktop/Bao_cao_do_an_tot_nghiep/backup_original/`
- **Script kiểm chứng toán học:** `/home/songnd/Desktop/Bao_cao_do_an_tot_nghiep/report_validation/verify_math.py`
- **Dữ liệu kiểm chứng & thực nghiệm:** `/home/songnd/Desktop/Bao_cao_do_an_tot_nghiep/report_validation/verified_results.json`, `/home/songnd/Desktop/Bao_cao_do_an_tot_nghiep/experiment_data/`

---

## 1. Bảng tổng hợp các lỗi đã phát hiện và khắc phục

| Vị trí báo cáo | Lỗi phát hiện | Nội dung đã sửa | Căn cứ mã nguồn | Trạng thái xác minh |
|---|---|---|---|---|
| Toàn Chương 4 (Mục 4.2–4.5) | Trùng lặp toàn bộ Mục 4.2/4.4, 4.3/4.5, Hình 4.1–4.4/4.5–4.8, Bảng 4.2/4.3 | Hợp nhất và tổ chức lại đúng 5 mục (4.1–4.5), cập nhật đánh số tự động và tham chiếu chéo | `bao_cao_Nguyen_Dinh_Song.tex` | Đã xác minh |
| Chương 2 – Mục 2.2.2 | Chưa phân biệt giới hạn token model card với cấu hình tokenizer | Ghi rõ model card khuyến nghị $256$ word pieces, còn mã nguồn đặt `max_length=512` | `ai-service/app/services/text_embedding_service.py` (dòng 30) | Đã xác minh |
| Chương 2 – Mục 2.5.2 | Công thức $\alpha_c$ quá dài bị cắt mất cuối dòng | Chuyển sang Bảng `tab:intent-multiplier` trình bày rõ ràng không tràn lề | `UserProfileService.java` (dòng 292–312) | Đã xác minh |
| Chương 2 – Mục 2.5.3, 2.5.4 | Gọi gom nhóm theo `category_id` là "phân cụm" dễ hiểu nhầm K-Means | Đổi toàn bộ thành "phân nhóm sở thích theo danh mục" | `UserProfileService.java` | Đã xác minh |
| Chương 2 – Mục 2.6.3 | Thiếu công thức clamp cho $S_{\text{vector}}$ và ghi nhầm Jaccard cho $S_{\text{spec}}$ | Bổ sung `max(0.0, min(1.0, rawSim))` cho $S_{\text{vector}}$ và đúng công thức `matched / max(1, |U_g|)` + fallback `0.65 / 0.70` cho $S_{\text{spec}}$ | `UnifiedRankingEngine.java` (dòng 137–139, 256–285) | Đã xác minh |
| Chương 2 – Mục 2.7 | Thứ tự $k=0,1,2$ chưa đúng thời gian mới nhất trước; làm tròn trung gian | Sắp xếp lại đúng thứ tự ($k=0$ hiện tại, $k=1$ cách 5p, $k=2$ cách 7 ngày), kiểm chứng toàn bộ bằng NumPy qua `verify_math.py` | `UserProfileService.java`, `UnifiedRankingEngine.java`, `report_validation/verify_math.py` | Đã xác minh |
| Chương 3 – Hình 3.6–3.9 | Use Case còn "Bộ lập lịch tác vụ", Kiến trúc còn Redis & thiếu tên lớp thực tế | Vẽ lại đồng bộ `recommendation_usecase_v3`, `recommendation_architecture_v3`, `recommendation_activity_v3`, `recommendation_sequence_v3` (.drawio + PNG 2x) | `UserRecommendationEventListener.java`, `PersonalizedRecommendationService.java`, `UnifiedRankingEngine.java` | Đã xác minh |
| Chương 3 – Hình 3.4 & Bảng 3.2 | ERD tổng thể nhỏ; Bảng 3.1 và 3.2 bị tràn/chồng chữ | Đưa `ERD_TechwiseAI` và `tab:rec-db-spec` sang trang ngang (`landscape`), căn chỉnh lại độ rộng cột `tab:backend-personal-design` | `bao_cao_Nguyen_Dinh_Song.tex` | Đã xác minh |
| Chương 4 – Mục 4.2 | Thiếu ảnh giỏ hàng, đánh giá, blog và chú thích phạm vi giao diện | Bổ sung `giohang.png`, `danhgia.png`, `blog.png` (không trùng lặp) và ghi rõ Chatbot/Image Search thuộc thành viên khác | `frontend/app/`, `frontend/components/` | Đã xác minh |
| Chương 4 – Mục 4.3.2 | Gộp chung Retrieval & Ranking; lộ full `sessionId` có chữ ký; JSON cắt lề; thiếu `EXPLAIN ANALYZE`; ảnh UI không khớp kịch bản Laptop | Tách thành 2 bảng (Bảng `tab:real-retrieval` & `tab:real-ranking` có kiểm chứng `verify_math.py`); ẩn HMAC (`****`) & bật `breaklines=true`; thêm kết quả `EXPLAIN ANALYZE` (`Seq Scan` + `Top-N heapsort` $4{,}613$ ms trên 582 dòng); ghi rõ chú thích cho `danh_rieng_cho_ban.jpg` | `UnifiedRankingEngine.java`, `ProductEmbeddingRepository.java`, PostgreSQL 17 | Đã xác minh |
| Chương 4 – Mục 4.4 | `TC05`, `TC08`, `TC13` chưa phân biệt phần đã chạy thật và phần chưa kiểm chứng đầy đủ; thiếu kiểm thử Frontend/Backend | Cập nhật trạng thái trung thực `Đạt một phần` cho `TC05`, `TC08`, `TC13`; bổ sung Bảng `tab:fb-functional-tests` cho Frontend/Backend cá nhân | `experiment_data/functional_tests.json`, `UserProfileService.java` | Đã xác minh |
| Chương 4 – Mục 4.5 | Chưa nêu rõ giới hạn Baseline, phạm vi đo thời gian khác nhau và cấu hình thử nghiệm | Nêu rõ phạm vi đo (SQL trực tiếp $0{,}96$ ms vs HTTP API $19{,}67$ ms), dùng "điểm phần trăm", làm rõ IDCG trên toàn bộ 582 SP | `experiment_data/ab_experiment_results.json` | Đã xác minh |
| Chương 5 & Tài liệu tham khảo | Thiếu nguồn trực tiếp mô hình `all-MiniLM-L6-v2`; làm rõ không tự huấn luyện mô hình | Bổ sung trích dẫn HuggingFace `all-MiniLM-L6-v2` và nêu rõ phạm vi tích hợp mô hình tiền huấn luyện | `bao_cao_Nguyen_Dinh_Song.tex` | Đã xác minh |

---

## 2. Các vấn đề chưa thể kiểm chứng đầy đủ (giữ nguyên trung thực)
1. **Chức năng Frontend & Backend cá nhân ngoài Recommendation (`FB02`, `FB03`, `FB04`):** Chưa chạy kịch bản kiểm thử tự động đầu-cuối (E2E) trên trình duyệt cho luồng Quên mật khẩu OTP, So sánh/Yêu thích, Giỏ hàng/Đặt hàng/VNPay và Đồng bộ đa tab; đã ghi nhận trung thực là *"Chưa chạy thực tế / Chưa chạy E2E"* trong Bảng `tab:fb-functional-tests`.
2. **Thử nghiệm tách biệt đóng góp riêng của Vector Embedding:** Thực nghiệm Mục 4.5 mới so sánh Baseline SQL (theo danh mục + phổ biến) với TechWiseAI Hybrid (Embedding + Hành vi + Giá + Thông số) trên 20 kịch bản mô phỏng; chưa xây dựng thêm nhánh trung gian SQL + Giá/Thông số không có Embedding để cô lập riêng phần đóng góp của vector.
3. **Kịch bản tắt `ai-service` khi thêm sản phẩm mới (`TC13`):** Đã xác minh `GET /recommendations/for-you` hoạt động độc lập khi vector đã có sẵn trong PostgreSQL, nhưng chưa chạy ca tạo sản phẩm mới trong lúc ngắt `ai-service` (nên đã đánh dấu `Đạt một phần`).
4. **Dữ liệu người dùng thực tế quy mô lớn:** Toàn bộ 20 kịch bản đánh giá đều là hành vi mô phỏng trên danh mục 582 sản phẩm; các ngưỡng thời gian và trọng số vẫn là tham số heuristic.
