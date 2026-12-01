# REPORT_REVIEW.md — Hồ sơ rà soát và đối chiếu mã nguồn báo cáo TechWiseAI

- **Báo cáo nguồn đã chỉnh sửa:** `/home/songnd/Desktop/Bao_cao_do_an_tot_nghiep/bao_cao_Nguyen_Dinh_Song.tex`
- **Bản PDF đầu ra:** `/home/songnd/Desktop/Bao_cao_do_an_tot_nghiep/bao_cao_Nguyen_Dinh_Song.pdf`
- **Bản sao lưu gốc:** `/home/songnd/Desktop/Bao_cao_do_an_tot_nghiep/backup_original/`
- **Mã nguồn đối chiếu:** `/home/songnd/Desktop/techwiseai` (giữ nguyên mã nguồn nghiệp vụ, không refactor hay chỉnh sửa thuật toán).

---

## 1. Xác nhận xử lý 16 lỗi đã phát hiện trong báo cáo cũ

| STT | Vấn đề trong báo cáo cũ | Sự thật trong mã nguồn đối chiếu | Cách khắc phục trong báo cáo mới |
|---|---|---|---|
| 1 | Bảng 2.1 ghi `ADD_TO_CART = 3.0`, ví dụ 2.3.6 ghi `4.0` | `InteractionEventType.java` định nghĩa enum cơ sở `ADD_TO_CART(3.0)`, nhưng `UserProfileService.recalculateProfile()` dùng trọng số tính hồ sơ `ADD_TO_CART = 4.5`, `PURCHASE = 6.0`, `FAVORITE = 3.5`, `VIEW >= 15s = 1.80`, `VIEW < 3s = 0.15`, `CLICK = 0.80` | Bảng 2.2 trình bày đầy đủ cả 2 tầng trọng số (enum cơ sở và trọng số tính hồ sơ); ví dụ 15 bước (Mục 2.7) sử dụng thống nhất `ADD_TO_CART = 4.50` |
| 2 | Công thức Hybrid Ranking không nhất quán giữa các trang (16, 46–47, 56) | `UnifiedRankingEngine.rankPersonalized()` tính: `0.50*S_vector + 0.25*S_behavior + 0.15*S_price + 0.10*S_spec` (không có `Brand Score`), fallback thiếu vector: `0.85*(0.50*S_behavior + 0.30*S_price + 0.20*S_spec)` | Thống nhất công thức trên toàn Chương 2, Chương 3, sơ đồ `rec_activity` / `rec_architecture` / `rec_sequence` và Chương 4 |
| 3 | Tỷ trọng `EXPLORING` không nhất quán (10%–30% vs 50%/50%) | `BehaviorScoringService.calculateWeights()`: `1..2` tương tác -> `vectorWeight = 0.25`; `3..5` tương tác -> `vectorWeight = 0.45`; `6..10` -> `0.70`; `>10` -> `0.85` | Trình bày chính xác tỷ trọng `0.25` và `0.45` ở Chương 2, Chương 3 và sơ đồ hoạt động |
| 4 | Chatbot mô tả vừa Gemini vừa Qwen | `rag-service/app/services/generator_service.py` & `config.py` dùng **Google Gemini** (`gemini-3.1-flash-lite`); `qwen` chỉ là cấu hình legacy không dùng | Thống nhất mô tả Chatbot RAG sử dụng **Google Gemini** (`gemini-3.1-flash-lite`) trong Chương 3 |
| 5 | Nhắc tới Redis Cache | Không có `spring-boot-starter-data-redis`, `RedisTemplate`, `@Cacheable` trong `pom.xml`, `compose.yaml` hay mã nguồn | Loại bỏ hoàn toàn Redis Cache khỏi văn bản và sơ đồ kiến trúc `rec_architecture.drawio`; ghi nhận thực tế chỉ có in-memory cache ở Frontend (`cachedRequest`) |
| 6 | Chưa đối chiếu chính xác chỉ mục HNSW | `V19`: `idx_products_embedding_hnsw` trên `products(embedding)` (`m=16, ef_construction=64`); `V21`: `idx_user_profile_vector` trên `user_recommendation_profiles(profile_vector)` (partial); `V13` & `V14` cho ảnh | Liệt kê chính xác 4 chỉ mục HNSW và tham số thực tế ở Mục 2.3.2 |
| 7 | Mô tả cơ chế bất đồng bộ chưa chính xác (nhắc Bộ lập lịch tác vụ) | Dùng `ApplicationEventPublisher` -> `UserRecommendationEventListener` (`@TransactionalEventListener(AFTER_COMMIT)`) -> `ExecutorService aiExecutor` (FixedThreadPool 2 threads) | Cập nhật đúng cơ chế sự kiện `AFTER_COMMIT` + `ExecutorService` trong Chương 2, 3, 4 và sơ đồ Use Case/Activity/Sequence |
| 8 | Chưa kiểm tra thực tế Guest Session, Login Merge & Logout Isolation | `SecureSessionService` dùng HMAC-SHA256 (`tw_guest_session`); `AuthController.login` gọi `mergeGuestSessionToUser`; `AuthController.logout` cấp `newGuestSession` mới. Phát hiện điểm bất đồng bộ nhỏ khi `mergeGuestSessionToUser` gọi `updateProfileAsync` trước khi commit | Trình bày đầy đủ luồng chuyển đổi định danh tại Mục 3.4.3, kiểm chứng bằng TC08 & TC09 và đưa lưu ý kỹ thuật vào Chương 5 |
| 9 | Công thức khoảng giá và ví dụ minh họa | `UserProfileService` dùng `[max(0, 0.65 * avgPrice), 1.45 * avgPrice]` (không phải `1.35`), kèm Bounded Session Recency, Category Intent Multiplier và trộn tối đa 3 cụm | Cập nhật đầy đủ toàn bộ công thức chính xác ở Mục 2.5 và ví dụ 15 bước minh họa thủ công ở Mục 2.7 |
| 10 | Thiếu cơ sở lựa chọn ngưỡng và trọng số | Các tham số (3s, 4s, 5s, 15s, 30p, 7 ngày, 30 ngày, trọng số) được đặt theo kinh nghiệm kỹ thuật | Ghi rõ tính chất heuristic ở Mục 2.4.2 và Chương 5 |
| 11 | Nhận định khẳng định hiệu quả khi chưa có minh chứng | Bổ sung chạy thử nghiệm thực tế (582 sản phẩm, 20 kịch bản) | Chỉ nêu các con số đã đo đạc thực tế tại Mục 4.3, 4.4, 4.5 |
| 12 | Tài liệu tham khảo xuất hiện 2 lần trong Mục lục | Do dùng đồng thời `\usepackage[nottoc]{tocbibind}` và `\addcontentsline{toc}{chapter}{TÀI LIỆU THAM KHẢO}` | Xóa `\addcontentsline` thừa tại phần Tài liệu tham khảo |
| 13 | Tên bảng và nội dung bị tràn lề | Bảng 8 cột dài quá `\textwidth`, công thức `\alpha_c` quá dài | Thu gọn độ rộng cột + `\scriptsize\setlength{\tabcolsep}{3.5pt}` và rút gọn nhãn công thức; kiểm tra log hết tràn lề bảng |
| 14 | Sơ đồ kiến trúc, ERD, Sequence khó đọc / sai lệch | Thiếu FDD, DFD, ERD riêng; sơ đồ cũ có Redis/lập lịch sai | Vẽ mới 7 file `.drawio` chuẩn Minimalist và xuất PNG 2x (`rec_fdd`, `rec_usecase`, `rec_activity`, `rec_architecture`, `rec_sequence`, `rec_dfd`, `rec_erd`) |
| 15 | Khoảng trắng thừa giữa bảng, hình và đoạn văn | Nhiều `\\\\` thừa ở cuối đoạn văn | Loại bỏ các `\\\\` thừa trong toàn bộ Chương 1–5 |
| 16 | Tính thống nhất tên đề tài và thông tin hành chính | Tên đề tài ở trang Nhiệm vụ khác trang bìa; môi trường chạy ghi Windows | Thống nhất tên đề tài; ghi rõ môi trường kiểm thử thực tế trên Linux/Docker |

---

## 2. Đối chiếu vị trí mã nguồn chính

- **Frontend:** `frontend/package.json`, `frontend/app/(client)/layout.tsx`, `frontend/app/(admin)/admin/layout.tsx`, `frontend/hooks/useProductTracking.ts`, `frontend/components/home/ForYouRecommendations.tsx`, `frontend/components/product/AiRecommendedCard.tsx`, `frontend/lib/api/recommendation/personalized.ts`, `frontend/lib/auth/auth.ts`, `frontend/lib/auth/tab-sync.ts`.
- **Backend Recommendation:** `backend/src/main/java/com/university/regulation/controller/recommendation/PersonalizedRecommendationController.java`, `service/recommendation/{ProductEmbeddingService,AiClient,UserInteractionService,UserProfileService,PersonalizedRecommendationService,ColdStartRecommendationService,UnifiedRankingEngine,BehaviorScoringService}.java`, `repository/{ProductEmbeddingRepository,UserInteractionRepository,UserRecommendationProfileRepository}.java`, `service/auth/SecureSessionService.java`.
- **Backend cá nhân khác:** `controller/{AuthController,BlogController,AdminBlogController,ReviewController,AdminReviewController,AdminProductController}.java`, `service/{AuthService,BlogService,ReviewService,ProductService}.java`.
- **Database Migrations:** `backend/src/main/resources/db/migration/{V3,V5,V9,V10,V12,V13,V14,V15,V17,V18,V19,V21,V22}__*.sql`.
- **AI Service:** `ai-service/app/api/embeddings.py`, `ai-service/app/services/text_embedding_service.py`, `rag-service/app/services/generator_service.py`.

---

## 3. Dữ liệu và minh chứng thực nghiệm đã lưu trữ

- `/home/songnd/Desktop/Bao_cao_do_an_tot_nghiep/experiment_data/deployment_evidence.json`
- `/home/songnd/Desktop/Bao_cao_do_an_tot_nghiep/experiment_data/functional_tests.json`
- `/home/songnd/Desktop/Bao_cao_do_an_tot_nghiep/experiment_data/ab_experiment_results.json`
- `/home/songnd/Desktop/Bao_cao_do_an_tot_nghiep/Image/ab_comparison_chart.png`
- `/home/songnd/Desktop/Bao_cao_do_an_tot_nghiep/diagrams/rec_*.drawio` (7 file nguồn Draw.io)

## 4. Vấn đề chưa thể xác minh / Lưu ý
- Toàn bộ thí nghiệm đánh giá chất lượng (Mục 4.5) được thực hiện bằng **20 kịch bản hành vi mô phỏng** trên danh mục **582 sản phẩm thực tế** do hệ thống chưa vận hành thương mại với tập nhật ký người dùng thật quy mô lớn.
- Các ngưỡng thời gian và trọng số vẫn là tham số heuristic, chưa tối ưu hóa qua thử nghiệm A/B trực tuyến với người dùng thật.
