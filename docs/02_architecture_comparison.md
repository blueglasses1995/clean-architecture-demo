# アーキテクチャ比較: Clean vs Onion vs Hexagonal

## 目次
1. [概要](#概要)
2. [Clean Architecture 詳細](#clean-architecture-詳細)
3. [Onion Architecture 詳細](#onion-architecture-詳細)
4. [Hexagonal Architecture 詳細](#hexagonal-architecture-詳細)
5. [詳細比較](#詳細比較)
6. [実装例による比較](#実装例による比較)
7. [どれを選ぶべきか](#どれを選ぶべきか)

---

## 概要

これら3つのアーキテクチャは、すべて**ドメイン駆動設計（DDD）**の原則に基づいており、以下の共通目標を持っています:

### 共通の目標
- ✅ ビジネスロジックの独立性
- ✅ テスタビリティの向上
- ✅ フレームワーク非依存
- ✅ データベース非依存
- ✅ UI非依存
- ✅ 保守性と拡張性の向上

### 起源と歴史

| アーキテクチャ | 提唱者 | 年 | 主な影響 |
|-------------|--------|-----|----------|
| Hexagonal (Ports & Adapters) | Alistair Cockburn | 2005 | ドメインとインフラの分離 |
| Onion Architecture | Jeffrey Palermo | 2008 | 同心円構造の導入 |
| Clean Architecture | Robert C. Martin | 2012 | レイヤー化と依存性規則の明確化 |

---

## Clean Architecture 詳細

### 構造の特徴

```
外側 → 内側への依存
┌───────────────────────────────────────┐
│  4. Frameworks & Drivers              │  ← 詳細実装
│     - Web, DB, UI, External APIs      │
├───────────────────────────────────────┤
│  3. Interface Adapters                │  ← 変換層
│     - Controllers, Gateways           │
│     - Presenters, View Models         │
├───────────────────────────────────────┤
│  2. Application Business Rules        │  ← ユースケース
│     - Use Cases                       │
│     - Application Services            │
├───────────────────────────────────────┤
│  1. Enterprise Business Rules         │  ← ドメイン
│     - Entities                        │
│     - Domain Services                 │
└───────────────────────────────────────┘
```

### 主要原則

#### 1. 依存性規則 (The Dependency Rule)
**最も重要な原則**: 依存性は常に外側から内側に向かう

```python
# ✅ 正しい: 外側が内側に依存
class UserController:  # Interface Adapters
    def __init__(self, use_case: CreateUserUseCase):  # Application
        self._use_case = use_case

# ❌ 間違い: 内側が外側に依存
class CreateUserUseCase:  # Application
    def __init__(self, controller: UserController):  # Interface Adapters
        self._controller = controller  # NG!
```

#### 2. 境界を越えるデータ
レイヤー境界を越えるデータは、内側に都合の良い形式である必要があります。

```python
# DTOを使用して境界を越える
@dataclass
class CreateUserRequest:  # 外側のDTO
    email: str
    name: str

class CreateUserUseCase:
    def execute(self, email: str, name: str) -> User:  # 内側のエンティティ
        # ビジネスロジック
        pass
```

### Clean Architectureの強み
- ✅ 4層構造が明確で理解しやすい
- ✅ 依存性規則が明示的
- ✅ 書籍やリソースが豊富
- ✅ 大規模プロジェクトでの実績

### Clean Architectureの課題
- ⚠️ 小規模プロジェクトでは過剰な場合がある
- ⚠️ 多くのインターフェースとDTOが必要
- ⚠️ ボイラープレートコードが増える

---

## Onion Architecture 詳細

### 構造の特徴

```
外側 → 内側への依存
┌───────────────────────────────┐
│  Infrastructure               │  ← 技術実装
│  - Persistence                │
│  - External Services          │
├───────────────────────────────┤
│  Application Services         │  ← アプリケーション層
│  - Use Cases                  │
│  - DTOs                       │
├───────────────────────────────┤
│  Domain Services              │  ← ドメインサービス
│  - Business Logic             │
├───────────────────────────────┤
│  Domain Model                 │  ← コア
│  - Entities                   │
│  - Value Objects              │
│  - Aggregates                 │
└───────────────────────────────┘
```

### 主要原則

#### 1. ドメインモデルの中心性
ドメインモデルがアーキテクチャの中心であり、他のすべてがそれを取り囲む。

```python
# ドメインモデル（中心）
class Order:
    """注文エンティティ - ビジネスルールを含む"""
    def __init__(self, order_id: str, customer_id: str):
        self.id = order_id
        self.customer_id = customer_id
        self.items: List[OrderItem] = []
        self.status = OrderStatus.PENDING

    def add_item(self, product_id: str, quantity: int, price: Money) -> None:
        """注文アイテムを追加"""
        if self.status != OrderStatus.PENDING:
            raise DomainException("Cannot add items to non-pending order")

        self.items.append(OrderItem(product_id, quantity, price))

    def calculate_total(self) -> Money:
        """合計金額を計算"""
        return sum((item.price * item.quantity for item in self.items), Money.zero())

    def submit(self) -> None:
        """注文を確定"""
        if not self.items:
            raise DomainException("Cannot submit empty order")
        if self.status != OrderStatus.PENDING:
            raise DomainException("Order already submitted")

        self.status = OrderStatus.SUBMITTED
```

#### 2. レイヤーの柔軟性
Onion Architectureはレイヤー数に関して柔軟で、プロジェクトに応じて調整可能。

```python
# シンプルな3層構造
# 1. Domain Model (Core)
# 2. Application Services
# 3. Infrastructure

# または複雑な5層構造
# 1. Domain Model
# 2. Domain Services
# 3. Application Services
# 4. API / UI
# 5. Infrastructure
```

#### 3. インターフェースの配置
インターフェース（抽象）は内側のレイヤーに配置され、実装は外側に配置される。

```python
# Domain Services層にインターフェースを配置
class IOrderRepository(ABC):
    @abstractmethod
    def save(self, order: Order) -> None:
        pass

# Infrastructure層に実装を配置
class SqlOrderRepository(IOrderRepository):
    def save(self, order: Order) -> None:
        # SQL実装
        pass
```

### Onion Architectureの強み
- ✅ ドメインモデルに最大の焦点
- ✅ DDDとの親和性が高い
- ✅ レイヤー構造が柔軟
- ✅ 複雑なビジネスロジックに適している

### Onion Architectureの課題
- ⚠️ レイヤー数が不明確な場合がある
- ⚠️ Clean Architectureより学習リソースが少ない
- ⚠️ 実装の自由度が高く、チーム間で差が出やすい

---

## Hexagonal Architecture 詳細

### 構造の特徴

```
        Driving Adapters (Primary)
        ┌──────────┐  ┌──────────┐
        │   REST   │  │   CLI    │
        │   API    │  │          │
        └────┬─────┘  └────┬─────┘
             │             │
       ┌─────▼─────────────▼─────┐
       │                          │
       │    Primary Ports         │  ← Input Ports
       │    (Use Case Interface)  │
       │                          │
       │  ┌────────────────────┐  │
       │  │                    │  │
       │  │   Domain Logic     │  │  ← Hexagon (Core)
       │  │   Business Rules   │  │
       │  │                    │  │
       │  └────────────────────┘  │
       │                          │
       │   Secondary Ports        │  ← Output Ports
       │   (Repository Interface) │
       │                          │
       └─────┬─────────────┬──────┘
             │             │
        ┌────▼─────┐  ┌────▼─────┐
        │ Database │  │ External │
        │ Adapter  │  │   API    │
        └──────────┘  └──────────┘
        Driven Adapters (Secondary)
```

### 主要概念

#### 1. ポート (Ports)
アプリケーションと外部世界の間のインターフェース

**Primary Ports (Driving Ports)**
- アプリケーションが提供するサービス
- ユースケースインターフェース
- 外部からアプリケーションへの入力

```python
# Primary Port
class CreateOrderPort(ABC):
    """注文作成ポート（ユースケースインターフェース）"""
    @abstractmethod
    def create_order(self, customer_id: str, items: List[OrderItemDto]) -> OrderDto:
        pass
```

**Secondary Ports (Driven Ports)**
- アプリケーションが必要とするサービス
- リポジトリやゲートウェイのインターフェース
- アプリケーションから外部への出力

```python
# Secondary Port
class OrderRepositoryPort(ABC):
    """注文リポジトリポート"""
    @abstractmethod
    def save(self, order: Order) -> None:
        pass

    @abstractmethod
    def find_by_id(self, order_id: str) -> Optional[Order]:
        pass
```

#### 2. アダプター (Adapters)
ポートの具体的な実装

**Primary Adapters (Driving Adapters)**
- UI、REST API、CLIなど
- 外部からの要求をポートに変換

```python
# Primary Adapter (REST API)
class OrderController:
    """REST APIアダプター"""
    def __init__(self, create_order_port: CreateOrderPort):
        self._create_order_port = create_order_port

    @post("/orders")
    def create_order(self, request: CreateOrderRequest) -> OrderResponse:
        # HTTPリクエストをドメインの概念に変換
        order_dto = self._create_order_port.create_order(
            customer_id=request.customer_id,
            items=request.items
        )
        # ドメインの結果をHTTPレスポンスに変換
        return OrderResponse.from_dto(order_dto)
```

**Secondary Adapters (Driven Adapters)**
- データベース、外部API、ファイルシステムなど
- ポートの要求を具体的な技術で実装

```python
# Secondary Adapter (Database)
class SqlOrderRepository(OrderRepositoryPort):
    """SQLアダプター"""
    def __init__(self, session: Session):
        self._session = session

    def save(self, order: Order) -> None:
        # ドメインエンティティをSQLに変換して保存
        order_model = self._to_model(order)
        self._session.add(order_model)
        self._session.commit()

    def find_by_id(self, order_id: str) -> Optional[Order]:
        # SQLからドメインエンティティに変換
        model = self._session.query(OrderModel).filter_by(id=order_id).first()
        return self._to_entity(model) if model else None
```

#### 3. ヘキサゴン (Hexagon)
中心のビジネスロジック

```python
# Hexagon (Core)
class CreateOrderUseCase(CreateOrderPort):
    """注文作成ユースケース（ヘキサゴンの一部）"""

    def __init__(
        self,
        order_repository: OrderRepositoryPort,  # Secondary Port
        product_gateway: ProductGatewayPort     # Secondary Port
    ):
        self._order_repository = order_repository
        self._product_gateway = product_gateway

    def create_order(self, customer_id: str, items: List[OrderItemDto]) -> OrderDto:
        # ビジネスルール: 商品の在庫確認
        for item in items:
            product = self._product_gateway.find_by_id(item.product_id)
            if not product or product.stock < item.quantity:
                raise InsufficientStockError(item.product_id)

        # ドメインエンティティの生成
        order = Order(
            order_id=self._generate_id(),
            customer_id=customer_id
        )

        # ビジネスロジックの実行
        for item in items:
            order.add_item(item.product_id, item.quantity, item.price)

        # 永続化
        self._order_repository.save(order)

        return OrderDto.from_entity(order)
```

### Hexagonal Architectureの強み
- ✅ ポートとアダプターの概念が明確
- ✅ 複数のアダプター（UI、API、CLI）を容易に追加可能
- ✅ テストが非常に容易（モックアダプター）
- ✅ 技術スタックの変更が容易

### Hexagonal Architectureの課題
- ⚠️ ポートとアダプターの区別が初学者には分かりにくい
- ⚠️ インターフェースが多くなる
- ⚠️ シンプルなCRUDアプリには過剰

---

## 詳細比較

### 1. レイヤー構造の比較

| レイヤー | Clean Architecture | Onion Architecture | Hexagonal Architecture |
|---------|-------------------|-------------------|----------------------|
| 最内層 | Entities | Domain Model | Hexagon (Business Logic) |
| 2層目 | Use Cases | Domain Services | - |
| 3層目 | Interface Adapters | Application Services | Ports |
| 最外層 | Frameworks & Drivers | Infrastructure | Adapters |

### 2. 依存性の方向

すべて同じ原則: **外側 → 内側**

```python
# すべてのアーキテクチャで共通
# ✅ 外側が内側のインターフェースに依存
class SqlUserRepository(UserRepository):  # 外側
    pass

# ❌ 内側が外側に依存してはいけない
class User:  # 内側
    def __init__(self, sql_repository: SqlUserRepository):  # NG!
        pass
```

### 3. インターフェースの配置

| アーキテクチャ | インターフェース配置 | 実装配置 |
|-------------|------------------|---------|
| Clean Architecture | Application層（Use Cases） | Infrastructure層 |
| Onion Architecture | Domain Services層 | Infrastructure層 |
| Hexagonal | Ports（ヘキサゴン内） | Adapters（ヘキサゴン外） |

### 4. 用語の対応関係

| Clean | Onion | Hexagonal |
|-------|-------|-----------|
| Entity | Domain Model | Entity |
| Use Case | Application Service | Use Case (Primary Port実装) |
| Repository Interface | IRepository | Secondary Port |
| Repository Implementation | Repository | Secondary Adapter |
| Controller | API/UI | Primary Adapter |

### 5. テスタビリティ

すべてモックを使った単体テストが容易:

```python
# Clean Architecture
def test_create_user():
    mock_repository = Mock(spec=UserRepository)
    use_case = CreateUserUseCase(mock_repository)
    # テスト

# Onion Architecture
def test_create_order():
    mock_repository = Mock(spec=IOrderRepository)
    service = OrderApplicationService(mock_repository)
    # テスト

# Hexagonal Architecture
def test_create_order():
    mock_repository = Mock(spec=OrderRepositoryPort)
    use_case = CreateOrderUseCase(mock_repository)
    # テスト
```

---

## 実装例による比較

同じ機能（ユーザー作成）を各アーキテクチャで実装した場合の比較:

### Clean Architecture

```python
# 1. Entity (Enterprise Business Rules)
class User:
    def __init__(self, user_id: str, email: str, name: str):
        self.id = user_id
        self.email = email
        self.name = name

# 2. Use Case (Application Business Rules)
class CreateUserUseCase:
    def __init__(self, user_repository: UserRepository):
        self._repository = user_repository

    def execute(self, email: str, name: str) -> User:
        if self._repository.find_by_email(email):
            raise ValueError("User already exists")
        user = User(self._generate_id(), email, name)
        self._repository.save(user)
        return user

# 3. Interface Adapter
class UserController:
    def __init__(self, use_case: CreateUserUseCase):
        self._use_case = use_case

    def create(self, request: CreateUserRequest) -> UserResponse:
        user = self._use_case.execute(request.email, request.name)
        return UserResponse.from_entity(user)

# 4. Framework & Driver
class SQLUserRepository(UserRepository):
    def save(self, user: User) -> None:
        # SQL実装
        pass
```

### Onion Architecture

```python
# 1. Domain Model (Core)
class User:
    def __init__(self, user_id: str, email: str, name: str):
        self.id = user_id
        self.email = email
        self.name = name

# 2. Domain Services
class IUserRepository(ABC):
    @abstractmethod
    def save(self, user: User) -> None:
        pass

# 3. Application Services
class UserApplicationService:
    def __init__(self, user_repository: IUserRepository):
        self._repository = user_repository

    def create_user(self, email: str, name: str) -> User:
        if self._repository.find_by_email(email):
            raise ValueError("User already exists")
        user = User(self._generate_id(), email, name)
        self._repository.save(user)
        return user

# 4. Infrastructure
class SqlUserRepository(IUserRepository):
    def save(self, user: User) -> None:
        # SQL実装
        pass
```

### Hexagonal Architecture

```python
# Hexagon (Core Business Logic)
class User:
    def __init__(self, user_id: str, email: str, name: str):
        self.id = user_id
        self.email = email
        self.name = name

# Secondary Port (Output)
class UserRepositoryPort(ABC):
    @abstractmethod
    def save(self, user: User) -> None:
        pass

# Primary Port (Input)
class CreateUserPort(ABC):
    @abstractmethod
    def create_user(self, email: str, name: str) -> User:
        pass

# Use Case (Hexagon内、Primary Port実装)
class CreateUserUseCase(CreateUserPort):
    def __init__(self, user_repository: UserRepositoryPort):
        self._repository = user_repository

    def create_user(self, email: str, name: str) -> User:
        if self._repository.find_by_email(email):
            raise ValueError("User already exists")
        user = User(self._generate_id(), email, name)
        self._repository.save(user)
        return user

# Primary Adapter (Driving)
class UserRestAdapter:
    def __init__(self, create_user_port: CreateUserPort):
        self._create_user = create_user_port

    @post("/users")
    def create(self, request: CreateUserRequest) -> UserResponse:
        user = self._create_user.create_user(request.email, request.name)
        return UserResponse.from_entity(user)

# Secondary Adapter (Driven)
class SqlUserRepositoryAdapter(UserRepositoryPort):
    def save(self, user: User) -> None:
        # SQL実装
        pass
```

### 実装の類似点
- すべて同じエンティティ（User）
- すべて同じビジネスロジック
- すべて依存性注入を使用
- すべてインターフェースで抽象化

### 実装の相違点
- 用語（Use Case vs Application Service vs Port）
- インターフェースの配置位置
- レイヤーの数と名前

---

## どれを選ぶべきか

### Clean Architecture を選ぶべき場合

✅ **適している:**
- 大規模なエンタープライズアプリケーション
- 長期的な保守が必要なプロジェクト
- チームメンバーが多い
- 明確なガイドラインが必要
- 豊富なドキュメントとコミュニティサポートが欲しい

❌ **適していない:**
- 小規模なプロトタイプ
- 短期間のプロジェクト
- シンプルなCRUDアプリケーション

### Onion Architecture を選ぶべき場合

✅ **適している:**
- DDD（ドメイン駆動設計）を採用
- 複雑なビジネスルールが中心
- ドメインモデルに最大の焦点を当てたい
- レイヤー構造に柔軟性が欲しい

❌ **適していない:**
- DDDの知識がないチーム
- シンプルなデータ中心のアプリケーション

### Hexagonal Architecture を選ぶべき場合

✅ **適している:**
- 複数のインターフェース（REST, GraphQL, CLI等）が必要
- 外部システムとの統合が多い
- アダプターの追加・変更が頻繁
- マイクロサービスアーキテクチャ

❌ **適していない:**
- インターフェースが単一（例: REST APIのみ）
- 外部依存が少ない
- シンプルなアプリケーション

### 実務的な推奨

#### 小規模プロジェクト (< 5人月)
```
シンプルな3層アーキテクチャで十分
├── domain/
├── application/
└── infrastructure/
```

#### 中規模プロジェクト (5-20人月)
**Clean Architecture** または **Onion Architecture** を推奨
- 明確なレイヤー分離
- 適度な柔軟性
- 保守性の向上

#### 大規模プロジェクト (20人月以上)
**Clean Architecture** を推奨
- 最も明確な構造
- 豊富なドキュメント
- チーム間の一貫性

#### マイクロサービス
**Hexagonal Architecture** を推奨
- 複数のアダプターが容易
- サービス間の境界が明確
- 独立したデプロイ

### ハイブリッドアプローチ

実際には、3つのアーキテクチャの良いところを組み合わせることも可能:

```python
# Clean Architectureのレイヤー構造
# + Hexagonal Architectureのポート/アダプター概念
# + Onion ArchitectureのDDD重視

project/
├── domain/              # Clean: Entities / Onion: Domain Model
│   ├── entities/
│   ├── value_objects/
│   └── domain_services/
├── application/         # Clean: Use Cases / Hexagonal: Ports
│   ├── use_cases/
│   └── ports/          # Hexagonal concept
│       ├── input/      # Primary Ports
│       └── output/     # Secondary Ports
└── infrastructure/      # Clean: Frameworks / Hexagonal: Adapters
    ├── adapters/       # Hexagonal concept
    │   ├── api/        # Primary Adapter
    │   └── persistence/ # Secondary Adapter
    └── config/
```

---

## まとめ

### 共通の価値観
3つすべてのアーキテクチャは以下を重視:
- ビジネスロジックの保護
- 依存性の適切な管理
- テスタビリティ
- 保守性

### 選択のポイント
1. **プロジェクトの規模**: 小規模ならシンプルに、大規模なら明確な構造を
2. **チームの経験**: 学習曲線を考慮
3. **ビジネスの複雑さ**: 複雑なら Onion、単純なら Clean
4. **インターフェースの数**: 多いなら Hexagonal
5. **長期的な保守**: Clean Architecture が最も実績豊富

### 実装の心得
- 原理原則を理解することが最重要
- 盲目的に従うのではなく、プロジェクトに合わせて調整
- 小さく始めて、必要に応じて複雑化
- チーム全体の理解と合意が不可欠
