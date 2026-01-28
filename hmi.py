import tkinter as tk
import threading
import io

# 외부 라이브러리 체크
try:
    import requests
    from PIL import Image, ImageTk
    HAS_LIBS = True
except ImportError:
    HAS_LIBS = False
    print("오류: requests와 pillow 라이브러리가 필요합니다.")

class MedievalTestApp:
    def __init__(self, root):
        self.root = root
        self.root.title("중세시대 직업 심리테스트 (HMI)")
        self.root.geometry("600x850")
        self.root.configure(bg="#f5f5dc")

        # --- 데이터 초기화 ---
        self.init_game_data()

        # --- 질문 리스트 (20문항) ---
        self.questions = [
            {"q": "1. 눈을 뜨니 낯선 중세시대의 숲속이다. 가장 먼저 눈에 띄는 것은?",
             "a": [("멀리 보이는 웅장한 성", "기사"), ("조용한 수도원의 종소리", "수도자"), ("시끌벅적한 시장 마을", "용병"), ("신비로운 약초와 식물들", "연금술사")]},
            {"q": "2. 배가 고파 식당에 들어갔다. 주머니에 돈이 없다면?",
             "a": [("식당 일을 돕고 밥을 얻어먹는다.", "대장장이"), ("노래를 불러주고 밥값을 대신한다.", "음유시인"), ("몰래 음식을 훔치거나 도망친다.", "용병"), ("신의 뜻이라며 자비를 구한다.", "성직자")]},
            {"q": "3. 길거리에서 누군가 지갑을 떨어뜨렸다.",
             "a": [("주인에게 돌려주며 사례를 거절한다.", "기사"), ("주위를 살피고 내 주머니에 넣는다.", "용병"), ("내용물을 확인하고 주인을 찾아준다.", "이단심문관"), ("돌려주며 재미있는 농담을 건넨다.", "광대")]},
            {"q": "4. 전쟁이 났다는 소식이 들린다. 당신의 반응은?",
             "a": [("명예를 위해 참전한다.", "기사"), ("전쟁은 야만적이다. 피난을 간다.", "수도자"), ("무기를 팔아 돈을 벌 기회다.", "대장장이"), ("혼란을 틈타 금지된 연구를 한다.", "연금술사")]},
            {"q": "5. 왕이 소원을 하나 들어주겠다고 한다.",
             "a": [("절대적인 권력", "이단심문관"), ("세상의 모든 지식", "연금술사"), ("평생 놀고 먹을 막대한 금화", "용병"), ("사람들의 사랑과 명성", "음유시인")]},
            {"q": "6. 친구가 억울한 누명을 쓰고 감옥에 갇혔다.",
             "a": [("감옥 문을 부수고 구출한다.", "대장장이"), ("법과 논리로 무죄를 변론한다.", "성직자"), ("간수를 매수한다.", "용병"), ("슬픈 노래로 여론을 움직인다.", "음유시인")]},
            {"q": "7. 전염병(흑사병)이 마을에 돌기 시작했다.",
             "a": [("기도를 통해 구원을 요청한다.", "수도자"), ("시체를 관찰하여 원인을 분석한다.", "연금술사"), ("마을을 통제하고 격리한다.", "기사"), ("마녀의 짓이다! 범인을 색출한다.", "이단심문관")]},
            {"q": "8. 누군가 당신에게 결투를 신청했다.",
             "a": [("정정당당하게 응한다.", "기사"), ("말로 구슬려 싸움을 피한다.", "음유시인"), ("함정을 파서 이긴다.", "용병"), ("바지를 내려 상대를 당황시킨다.", "광대")]},
            {"q": "9. 당신의 손재주는 어떤 편인가?",
             "a": [("무엇이든 뚝딱뚝딱 잘 만든다.", "대장장이"), ("약물 배합 등 섬세한 작업에 능하다.", "연금술사"), ("그림이나 악기 연주에 소질이 있다.", "음유시인"), ("손보다는 입이 더 발달했다.", "성직자")]},
            {"q": "10. 당신이 가장 참을 수 없는 것은?",
             "a": [("지루함", "광대"), ("불의와 악행", "기사"), ("손해 보는 것", "용병"), ("무질서와 혼란", "이단심문관")]},
            {"q": "11. 숲속에서 길을 잃었다. 대처법은?",
             "a": [("별자리를 보고 방향을 찾는다.", "수도자"), ("높은 나무에 올라 지형을 본다.", "용병"), ("숲의 정령에게 말을 걸어본다.", "음유시인"), ("그냥 걷다 보면 나온다.", "대장장이")]},
            {"q": "12. 화려한 귀족들의 파티에 초대받았다.",
             "a": [("분위기를 주도하며 춤춘다.", "광대"), ("구석에서 사람들의 약점을 관찰한다.", "이단심문관"), ("음식만 조용히 먹는다.", "대장장이"), ("인맥을 넓히려 노력한다.", "성직자")]},
            {"q": "13. 당신에게 '성공'이란?",
             "a": [("역작을 남기는 것", "대장장이"), ("진리를 깨우치는 것", "연금술사"), ("남들 위에 군림하는 것", "성직자"), ("자유롭게 사는 것", "음유시인")]},
            {"q": "14. 수상한 노파가 묘약(포션)을 건넨다.",
             "a": [("성분을 분석해보고 마신다.", "연금술사"), ("즉시 버리거나 신고한다.", "이단심문관"), ("다른 사람에게 먼저 먹여본다.", "용병"), ("재미있을 것 같으니 원샷한다.", "광대")]},
            {"q": "15. 어떤 죽음을 맞이하고 싶은가?",
             "a": [("전장에서 명예롭게", "기사"), ("기도 중에 평온하게", "수도자"), ("웃음 속에서 즐겁게", "광대"), ("작업실에서 일하다가", "대장장이")]},
            {"q": "16. 마을 광장에 사람들이 모여있다. 무슨 일일까?",
             "a": [("새로운 왕의 포고문 발표", "성직자"), ("유랑 극단의 공연", "광대"), ("공개 처형식", "이단심문관"), ("신기한 물건을 파는 상인", "연금술사")]},
            {"q": "17. 당신이 영주라면 세금은 어떻게 걷을까?",
             "a": [("공정하게 걷고 백성을 보호한다.", "기사"), ("최대한 많이 걷어 내 창고를 채운다.", "용병"), ("교회에 기부하면 면세해준다.", "성직자"), ("가진 만큼 내도록 한다.", "수도자")]},
            {"q": "18. 무인도에 가져갈 한 가지 물건은?",
             "a": [("튼튼한 칼", "기사"), ("성경책이나 경전", "수도자"), ("망치와 도구 세트", "대장장이"), ("말하는 앵무새", "광대")]},
            {"q": "19. 사람들이 당신을 어떻게 기억해주길 바라는가?",
             "a": [("용감했던 영웅", "기사"), ("지혜로웠던 현자", "연금술사"), ("무자비했던 심판자", "이단심문관"), ("유쾌했던 친구", "광대")]},
            {"q": "20. 마지막 질문. 지금 눈앞에 타임머신이 있다.",
             "a": [("원래 세계로 돌아간다.", "용병"), ("중세에 남아 역사를 바꾼다.", "성직자"), ("미래의 기술을 가져와 적용한다.", "연금술사"), ("어디든 발길 닿는 대로 떠난다.", "음유시인")]}
        ]
        
        # --- 결과 텍스트 및 키워드 ---
        self.results = {
            "기사": ("【왕실 기사】", "명예와 충성심으로 무장한 당신.\n불의를 참지 못하며, 리더십이 뛰어납니다."),
            "수도자": ("【수도원 필사본 담당자】", "세속의 욕심을 버린 평화주의자.\n조용한 곳에서 지혜를 탐구하는 것을 즐깁니다."),
            "성직자": ("【야망 있는 고위 성직자】", "사람들을 이끄는 카리스마와 정치력이 있습니다.\n질서를 중시하며 권위적인 면모도 보입니다."),
            "음유시인": ("【방랑하는 음유시인】", "자유로운 영혼의 소유자.\n어디에 얽매이지 않으며, 감수성이 풍부합니다."),
            "대장장이": ("【마을 대장장이】", "성실하고 묵묵한 장인 정신의 소유자.\n말보다는 행동으로 보여주는 믿음직한 사람입니다."),
            "용병": ("【냉철한 용병】", "실리와 생존을 최우선으로 하는 현실주의자.\n감정에 휘둘리지 않고 상황을 판단합니다."),
            "광대": ("【궁정 광대】", "웃음 뒤에 날카로운 통찰력을 숨긴 천재.\n남들의 눈치를 빠르게 읽고 분위기를 조종합니다."),
            "연금술사": ("【괴짜 연금술사】", "남들이 이해 못 할 호기심으로 가득 찬 탐구자.\n엉뚱하지만 기발한 아이디어가 넘칩니다."),
            "이단심문관": ("【광기의 이단 심문관】", "자신만의 정의에 집착하는 완벽주의자.\n한번 꽂히면 끝을 봐야 하는 무서운 집념이 있습니다.")
        }
        
        self.search_keywords = {
            "기사": "medieval,knight,armor", "수도자": "medieval,monk,priest", "성직자": "bishop,medieval,church",
            "음유시인": "medieval,bard,musician", "대장장이": "blacksmith,anvil,hammer", "용병": "warrior,mercenary,sword",
            "광대": "jester,clown,circus", "연금술사": "potion,chemistry,magic", "이단심문관": "gothic,dark,judge"
        }

        # UI 컨테이너 (프레임)
        self.question_frame = tk.Frame(self.root, bg="#f5f5dc")
        self.result_frame = tk.Frame(self.root, bg="#f5f5dc")
        
        self.create_question_widgets()
        self.load_question()

    def init_game_data(self):
        """게임 데이터(점수, 진행상황) 초기화"""
        self.scores = {
            "기사": 0, "수도자": 0, "성직자": 0, "음유시인": 0,
            "대장장이": 0, "용병": 0, "광대": 0, "연금술사": 0, "이단심문관": 0
        }
        self.history = [] # 뒤로가기를 위해 선택한 직업을 저장
        self.current_q_index = 0

    def create_question_widgets(self):
        self.question_frame.pack(fill="both", expand=True)
        
        # 상단 타이틀
        tk.Label(self.question_frame, text="Middle Age Job Test", font=("Garamond", 20, "bold"), bg="#f5f5dc", fg="#555").pack(pady=20)

        # 질문 텍스트
        self.lbl_question = tk.Label(self.question_frame, text="", font=("맑은 고딕", 13, "bold"), 
                                     wraplength=500, bg="#f5f5dc", justify="center")
        self.lbl_question.pack(pady=20)

        # 답변 버튼 영역
        self.btn_frame = tk.Frame(self.question_frame, bg="#f5f5dc")
        self.btn_frame.pack(pady=10)
        
        self.buttons = []
        for i in range(4):
            btn = tk.Button(self.btn_frame, text="", font=("맑은 고딕", 11), width=50, height=2,
                            bg="white", activebackground="#e0e0e0", relief="groove",
                            command=lambda idx=i: self.answer_clicked(idx))
            btn.pack(pady=5)
            self.buttons.append(btn)
            
        # 뒤로가기 버튼
        self.btn_back = tk.Button(self.question_frame, text="◀ 뒤로가기", command=self.go_back,
                                  font=("맑은 고딕", 10), bg="#e0e0e0", state="disabled")
        self.btn_back.pack(pady=10)

        # 진행률
        self.lbl_progress = tk.Label(self.question_frame, text="", font=("맑은 고딕", 10), bg="#f5f5dc", fg="#888")
        self.lbl_progress.pack(pady=10)

    def load_question(self):
        if self.current_q_index < len(self.questions):
            # 질문 화면 보이기, 결과 화면 숨기기
            self.result_frame.pack_forget()
            self.question_frame.pack(fill="both", expand=True)

            q_data = self.questions[self.current_q_index]
            self.lbl_question.config(text=q_data["q"])
            
            for i, (ans_text, target) in enumerate(q_data["a"]):
                self.buttons[i].config(text=ans_text, state="normal")
            
            # 첫 번째 질문이면 뒤로가기 비활성화
            if self.current_q_index == 0:
                self.btn_back.config(state="disabled", bg="#f0f0f0")
            else:
                self.btn_back.config(state="normal", bg="#e0e0e0")

            self.lbl_progress.config(text=f"Question {self.current_q_index + 1} / {len(self.questions)}")
        else:
            self.show_result_screen()

    def answer_clicked(self, choice_index):
        target_role = self.questions[self.current_q_index]["a"][choice_index][1]
        
        # 점수 추가 및 히스토리 저장
        if target_role in self.scores:
            self.scores[target_role] += 1
            
        self.history.append(target_role) # 내가 뭘 골랐는지 저장 (뒤로가기 용)
        self.current_q_index += 1
        self.load_question()

    def go_back(self):
        """뒤로 가기 기능: 점수 취소 및 인덱스 감소"""
        if self.current_q_index > 0 and self.history:
            # 마지막 선택 취소
            last_role = self.history.pop()
            if last_role in self.scores:
                self.scores[last_role] -= 1
            
            self.current_q_index -= 1
            self.load_question()

    def show_result_screen(self):
        # 질문 프레임 숨기기
        self.question_frame.pack_forget()
        self.result_frame.pack(fill="both", expand=True)
        
        # 기존 결과 위젯 초기화 (다시하기를 위해)
        for widget in self.result_frame.winfo_children():
            widget.destroy()

        self.loading_lbl = tk.Label(self.result_frame, text="결과 분석 중...\n(이미지를 다운로드하고 있습니다)", 
                                    font=("맑은 고딕", 14), bg="#f5f5dc")
        self.loading_lbl.pack(pady=100)
        
        best_role = max(self.scores, key=self.scores.get)
        
        # 스레드 시작
        thread = threading.Thread(target=self.download_and_show, args=(best_role,))
        thread.start()

    def download_and_show(self, role):
        img_data = None
        if HAS_LIBS:
            try:
                keywords = self.search_keywords.get(role, "medieval")
                url = f"https://loremflickr.com/400/400/{keywords}"
                print(f"다운로드 중: {url}")
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    img_bytes = io.BytesIO(response.content)
                    load = Image.open(img_bytes)
                    img_data = ImageTk.PhotoImage(load)
            except Exception as e:
                print(f"이미지 실패: {e}")

        self.root.after(0, lambda: self.display_final_result(role, img_data))

    def display_final_result(self, role, img_data):
        # 로딩 문구 삭제
        if self.loading_lbl:
            self.loading_lbl.destroy()
        
        role_title, role_desc = self.results[role]
        
        tk.Label(self.result_frame, text="당신의 운명은...", font=("맑은 고딕", 15), bg="#f5f5dc").pack(pady=10)

        if img_data:
            img_lbl = tk.Label(self.result_frame, image=img_data, bg="#f5f5dc")
            img_lbl.image = img_data
            img_lbl.pack(pady=15)
        else:
            tk.Label(self.result_frame, text="[이미지 로드 실패]", bg="#f5f5dc", fg="red").pack(pady=20)

        tk.Label(self.result_frame, text=role_title, font=("궁서", 24, "bold"), bg="#f5f5dc", fg="#333").pack(pady=10)
        tk.Label(self.result_frame, text=role_desc, font=("맑은 고딕", 13), bg="#f5f5dc", justify="center").pack(pady=10)
        
        # 버튼 박스 (다시하기 / 종료)
        btn_box = tk.Frame(self.result_frame, bg="#f5f5dc")
        btn_box.pack(pady=30)
        
        tk.Button(btn_box, text="🔄 다시 하기", command=self.restart_game, 
                  width=15, height=2, bg="#aaddaa", font=("맑은 고딕", 11, "bold")).pack(side="left", padx=10)
        
        tk.Button(btn_box, text="❌ 종료", command=self.root.quit, 
                  width=15, height=2, bg="#ddaaaa", font=("맑은 고딕", 11, "bold")).pack(side="left", padx=10)

    def restart_game(self):
        """게임을 초기화하고 처음으로 돌아감"""
        self.init_game_data() # 점수 초기화
        self.load_question()  # 1번 질문 로드

if __name__ == "__main__":
    root = tk.Tk()
    app = MedievalTestApp(root)
    root.mainloop()