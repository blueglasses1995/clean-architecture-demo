# Clean Architecture Demo with FastAPI

Clean Architecture（クリーンアーキテクチャ）の参考実装です。FastAPIを使用してユーザーと商品管理APIを実装しています。

## 📚 ドキュメント

- [Clean Architecture カリキュラム](docs/01_clean_architecture_curriculum.md) - 全体像、思想、詳細解説
- [アーキテクチャ比較](docs/02_architecture_comparison.md) - Onion Architecture、Hexagonal Architectureとの比較

## 🏗️ プロジェクト構造

```
clean-architecture-demo/
├── src/                           # ソースコード
│   ├── domain/                    # 1. Enterprise Business Rules（最内層）
│   │   ├── entities/              # エンティティ（User, Product）
│   │   ├── value_objects/         # 値オブジェクト（Email, Money）
│   │   └── exceptions/            # ドメイン例外
│   │
│   ├── application/               # 2. Application Business Rules
│   │   ├── use_cases/             # ユースケース
│   │   └── interfaces/            # リポジトリインターフェース
│   │
│   ├── infrastructure/            # 4. Frameworks & Drivers（最外層）
│   │   ├── database/              # データベース設定とモデル
│   │   ├── repositories/          # リポジトリ実装
│   │   └── security.py            # パスワードハッシャー実装
│   │
│   ├── presentation/              # 3. Interface Adapters
│   │   ├── api/                   # FastAPI エンドポイント
│   │   ├── schemas/               # Pydantic スキーマ（DTO）
│   │   └── dependencies/          # 依存性注入設定
│   │
│   ├── config.py                  # アプリケーション設定
│   └── main.py                    # エントリーポイント
│
├── tests/                         # テスト
│   ├── unit/                      # 単体テスト
│   │   ├── domain/                # ドメイン層のテスト
│   │   └── application/           # アプリケーション層のテスト
│   └── integration/               # 統合テスト
│
├── docs/                          # ドキュメント
├── requirements.txt               # Python依存関係
├── pyproject.toml                 # プロジェクト設定
└── README.md                      # このファイル
```

## 🎯 Clean Architecture の4つの層

### 1️⃣ Domain層（Enterprise Business Rules）
**最も重要で変更されにくい層**

- **Entities**: ビジネスルールをカプセル化
  - `User`: ユーザーエンティティ
  - `Product`: 商品エンティティ
- **Value Objects**: 不変の値オブジェクト
  - `Email`: メールアドレス
  - `Money`: 金額（通貨付き）
- **Exceptions**: ドメイン固有の例外

```python
# 例: User エンティティ
class User:
    def deactivate(self) -> None:
        """ビジネスルール: アクティブなユーザーのみ非アクティブ化可能"""
        if not self.is_active:
            raise BusinessRuleViolationError("User is already inactive")
        self.is_active = False
```

### 2️⃣ Application層（Application Business Rules）
**ユースケースを実装する層**

- **Use Cases**: アプリケーション固有のビジネスロジック
  - `CreateUserUseCase`: ユーザー作成
  - `CreateProductUseCase`: 商品作成
- **Interfaces**: リポジトリやサービスのインターフェース
  - `UserRepository`: ユーザーリポジトリの抽象
  - `ProductRepository`: 商品リポジトリの抽象

```python
# 例: CreateUserUseCase
class CreateUserUseCase:
    def execute(self, command: CreateUserCommand) -> User:
        # ビジネスルール: 重複チェック
        if self._user_repository.exists_by_email(command.email):
            raise DuplicateEntityError(f"User with email {command.email} already exists")

        # エンティティ生成
        user = User.create(...)
        self._user_repository.save(user)
        return user
```

### 3️⃣ Presentation層（Interface Adapters）
**データの形式を変換する層**

- **API Controllers**: FastAPIエンドポイント
- **Schemas**: Pydantic DTOs（Data Transfer Objects）
- **Dependencies**: 依存性注入の設定

```python
# 例: User Controller
@router.post("/users", response_model=UserResponse)
def create_user(
    request: UserCreateRequest,
    use_case: CreateUserUseCase = Depends(get_create_user_use_case),
) -> UserResponse:
    user = use_case.execute(CreateUserCommand(...))
    return UserResponse.from_entity(user)
```

### 4️⃣ Infrastructure層（Frameworks & Drivers）
**技術的な詳細を実装する層**

- **Database**: SQLAlchemy モデルとDB設定
- **Repositories**: リポジトリの具体的実装
- **Security**: パスワードハッシュなどの実装

```python
# 例: Repository実装
class SQLAlchemyUserRepository(UserRepository):
    def save(self, user: User) -> None:
        user_model = UserModel(...)
        self._session.add(user_model)
        self._session.commit()
```

## 🔑 重要な原則

### 依存性規則（The Dependency Rule）
**最も重要**: 依存性は常に外側から内側に向かう

```
Infrastructure → Presentation → Application → Domain
      ↓              ↓              ↓
   (具体)        (適応)         (抽象)
```

- ✅ 外側の層は内側の層に依存できる
- ❌ 内側の層は外側の層に依存してはいけない
- 💡 依存性逆転の原則（DIP）を使用してこれを実現

### 依存性注入（Dependency Injection）

```python
# Application層がインターフェースを定義
class UserRepository(ABC):
    @abstractmethod
    def save(self, user: User) -> None:
        pass

# Infrastructure層が実装を提供
class SQLAlchemyUserRepository(UserRepository):
    def save(self, user: User) -> None:
        # 具体的な実装
        pass

# Presentation層で注入
def get_user_repository(db: Session = Depends(get_db)) -> UserRepository:
    return SQLAlchemyUserRepository(db)
```

## 🚀 セットアップと実行

### 前提条件
- Python 3.10 以上
- pip または poetry

### インストール

```bash
# 依存関係のインストール
pip install -r requirements.txt

# または poetry を使用
poetry install
```

### 環境設定

```bash
# .env ファイルの作成
cp .env.example .env

# 必要に応じて設定を編集
# DATABASE_URL=postgresql://user:password@localhost:5432/dbname
```

### アプリケーションの起動

```bash
# 開発サーバーの起動
python -m src.main

# または uvicorn を直接使用
uvicorn src.main:app --reload
```

アプリケーションは http://localhost:8000 で起動します。

### API ドキュメント

起動後、以下のURLでAPIドキュメントにアクセスできます:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🧪 テスト

### すべてのテストを実行

```bash
pytest
```

### カバレッジ付きでテスト実行

```bash
pytest --cov=src --cov-report=html
```

### 単体テストのみ実行

```bash
pytest tests/unit/
```

### 統合テストのみ実行

```bash
pytest tests/integration/
```

## 📋 API エンドポイント

### Users（ユーザー）

| メソッド | エンドポイント | 説明 |
|---------|---------------|------|
| POST | `/api/v1/users` | ユーザーを作成 |
| GET | `/api/v1/users/{user_id}` | ユーザーを取得 |
| GET | `/api/v1/users` | ユーザー一覧を取得 |
| PUT | `/api/v1/users/{user_id}` | ユーザーを更新 |
| POST | `/api/v1/users/{user_id}/deactivate` | ユーザーを非アクティブ化 |
| DELETE | `/api/v1/users/{user_id}` | ユーザーを削除 |

### Products（商品）

| メソッド | エンドポイント | 説明 |
|---------|---------------|------|
| POST | `/api/v1/products` | 商品を作成 |
| GET | `/api/v1/products/{product_id}` | 商品を取得 |
| GET | `/api/v1/products` | 商品一覧を取得 |
| GET | `/api/v1/products/search?name={name}` | 商品を検索 |
| PUT | `/api/v1/products/{product_id}` | 商品を更新 |
| POST | `/api/v1/products/{product_id}/stock/add` | 在庫を追加 |
| POST | `/api/v1/products/{product_id}/stock/reduce` | 在庫を削減 |
| DELETE | `/api/v1/products/{product_id}` | 商品を削除 |

## 💡 使用例

### ユーザーを作成

```bash
curl -X POST "http://localhost:8000/api/v1/users" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "name": "John Doe",
    "password": "securepassword123"
  }'
```

### 商品を作成

```bash
curl -X POST "http://localhost:8000/api/v1/products" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Laptop",
    "description": "High-performance laptop",
    "price": 1299.99,
    "currency": "USD",
    "stock": 50
  }'
```

### 商品一覧を取得

```bash
curl "http://localhost:8000/api/v1/products?skip=0&limit=10"
```

## 🎓 学習ポイント

### 1. レイヤーの独立性
各レイヤーは独立してテスト可能:

```python
# Domain層のテスト - 依存なし
def test_user_deactivate():
    user = User.create(...)
    user.deactivate()
    assert user.is_active is False

# Application層のテスト - モックを使用
def test_create_user_use_case():
    mock_repository = Mock(spec=UserRepository)
    use_case = CreateUserUseCase(mock_repository, ...)
    # テスト実行
```

### 2. ビジネスロジックの保護
ドメイン層はフレームワークに依存しない:

```python
# ❌ 悪い例
class User:
    def save(self):
        db.session.add(self)  # データベースに依存

# ✅ 良い例
class User:
    def deactivate(self):
        self.is_active = False  # ビジネスロジックのみ
```

### 3. 依存性の方向
常に外側から内側:

```
Controller → UseCase → Entity
   ↓           ↓         ↓
 HTTP      ビジネス    ドメイン
          ロジック     ルール
```

## 🔧 カスタマイズ

### データベースの変更

PostgreSQLを使用する場合:

```python
# .env
DATABASE_URL=postgresql://user:password@localhost:5432/dbname
```

### 新しいエンティティの追加

1. `src/domain/entities/` にエンティティを作成
2. `src/application/interfaces/` にリポジトリインターフェースを追加
3. `src/application/use_cases/` にユースケースを実装
4. `src/infrastructure/repositories/` にリポジトリ実装を追加
5. `src/presentation/api/` にエンドポイントを追加

## 📖 参考資料

- [Clean Architecture by Robert C. Martin](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)
- [Onion Architecture by Jeffrey Palermo](https://jeffreypalermo.com/2008/07/the-onion-architecture-part-1/)
- [Hexagonal Architecture by Alistair Cockburn](https://alistair.cockburn.us/hexagonal-architecture/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

## ✨ ベストプラクティス

1. **依存性規則を守る**: 常に外側から内側への依存
2. **エンティティにロジックを集約**: アネミックドメインモデルを避ける
3. **小さなユースケース**: 1つのユースケース = 1つの責務
4. **DTOで境界を明確に**: エンティティを直接公開しない
5. **テストファースト**: モックを活用した単体テスト

## 🤝 貢献

プルリクエストを歓迎します！大きな変更の場合は、まずissueを開いて変更内容を議論してください。

## 📝 ライセンス

MIT License

## 👨‍💻 作者

Clean Architecture Demo Project

---

**Happy Coding! 🎉**
