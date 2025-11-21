# Clean Architecture カリキュラム

## 目次
1. [Clean Architecture の全体像](#clean-architecture-の全体像)
2. [Clean Architecture の思想](#clean-architecture-の思想)
3. [アーキテクチャ詳細](#アーキテクチャ詳細)
4. [他のアーキテクチャとの比較](#他のアーキテクチャとの比較)
5. [実践的な実装ガイド](#実践的な実装ガイド)

---

## Clean Architecture の全体像

### 概要
Clean Architectureは、Robert C. Martin（通称Uncle Bob）が提唱したソフトウェアアーキテクチャパターンです。ビジネスロジックを技術的な詳細から分離し、テスト可能で保守性の高いシステムを構築することを目的としています。

### 基本構造
Clean Architectureは同心円状のレイヤー構造を持ち、以下の4つの主要レイヤーで構成されます:

```
┌─────────────────────────────────────────┐
│    Frameworks & Drivers (最外層)        │  ← Web, DB, External Interfaces
├─────────────────────────────────────────┤
│    Interface Adapters (適応層)          │  ← Controllers, Presenters, Gateways
├─────────────────────────────────────────┤
│    Application Business Rules (適用層)  │  ← Use Cases
├─────────────────────────────────────────┤
│    Enterprise Business Rules (中核層)   │  ← Entities
└─────────────────────────────────────────┘
```

### 重要な原則
1. **依存性の方向**: 外側から内側への単方向の依存
2. **ビジネスロジックの独立性**: 中心部はフレームワークやデータベースに依存しない
3. **テスタビリティ**: モックやスタブを使った単体テストが容易
4. **独立したデプロイ可能性**: 各レイヤーを独立して変更・デプロイ可能

---

## Clean Architecture の思想

### 1. 関心の分離 (Separation of Concerns)
各レイヤーは明確な責任を持ち、他のレイヤーの実装詳細を知る必要がありません。

**利点:**
- コードの理解が容易
- 変更の影響範囲が限定的
- 並行開発が可能

### 2. 依存性逆転の原則 (Dependency Inversion Principle)
高レベルモジュールは低レベルモジュールに依存せず、両者とも抽象に依存します。

**実装方法:**
- インターフェース（抽象）を定義
- 外側のレイヤーが内側のインターフェースを実装
- 依存性注入（DI）を活用

```python
# 良い例: Domain層がインターフェースを定義
class UserRepository(ABC):
    @abstractmethod
    def find_by_id(self, user_id: str) -> User:
        pass

# Infrastructure層が実装を提供
class SQLUserRepository(UserRepository):
    def find_by_id(self, user_id: str) -> User:
        # 具体的なDB操作
        pass
```

### 3. ビジネスルールの保護
ビジネスルール（エンティティとユースケース）は、UIやデータベースなどの技術的な詳細から完全に独立しています。

**メリット:**
- フレームワーク変更の影響を受けない
- データベース移行が容易
- UIの変更がビジネスロジックに影響しない

### 4. テスト駆動開発 (TDD) のサポート
各レイヤーが独立しているため、モックやスタブを使った単体テストが非常に容易です。

---

## アーキテクチャ詳細

### レイヤー1: Entities（エンティティ層）
**責務:** エンタープライズ全体のビジネスルールをカプセル化

**特徴:**
- 最も変更されにくい
- 他のどの層にも依存しない
- ドメインオブジェクトとビジネスルールを含む

**実装例:**
```python
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class User:
    """ユーザーエンティティ"""
    id: str
    email: str
    name: str
    created_at: datetime
    is_active: bool = True

    def deactivate(self) -> None:
        """ユーザーを非アクティブ化"""
        if not self.is_active:
            raise ValueError("User is already inactive")
        self.is_active = False

    def activate(self) -> None:
        """ユーザーをアクティブ化"""
        if self.is_active:
            raise ValueError("User is already active")
        self.is_active = True

    def change_email(self, new_email: str) -> None:
        """メールアドレスを変更"""
        if not self._is_valid_email(new_email):
            raise ValueError("Invalid email format")
        self.email = new_email

    @staticmethod
    def _is_valid_email(email: str) -> bool:
        """メールアドレスのバリデーション"""
        return "@" in email and "." in email.split("@")[1]
```

### レイヤー2: Use Cases（ユースケース層）
**責務:** アプリケーション固有のビジネスルールを実装

**特徴:**
- システムのすべてのユースケースをカプセル化
- エンティティへの出入りを調整
- データベースやUIには依存しない

**実装例:**
```python
from abc import ABC, abstractmethod
from typing import Optional

class UserRepository(ABC):
    """ユーザーリポジトリインターフェース"""
    @abstractmethod
    def save(self, user: User) -> None:
        pass

    @abstractmethod
    def find_by_id(self, user_id: str) -> Optional[User]:
        pass

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        pass

class CreateUserUseCase:
    """ユーザー作成ユースケース"""

    def __init__(self, user_repository: UserRepository):
        self._user_repository = user_repository

    def execute(self, email: str, name: str) -> User:
        """ユーザーを作成"""
        # ビジネスルール: 同じメールアドレスは登録できない
        existing_user = self._user_repository.find_by_email(email)
        if existing_user:
            raise ValueError(f"User with email {email} already exists")

        # エンティティの生成
        user = User(
            id=self._generate_id(),
            email=email,
            name=name,
            created_at=datetime.now()
        )

        # 永続化
        self._user_repository.save(user)

        return user

    def _generate_id(self) -> str:
        import uuid
        return str(uuid.uuid4())
```

### レイヤー3: Interface Adapters（インターフェース適応層）
**責務:** データの形式を変換（ユースケース ↔ 外部システム）

**コンポーネント:**
- **Controllers**: 入力を受け取りユースケースを実行
- **Presenters**: ユースケースの結果を整形
- **Gateways**: 外部サービスへのアクセスを抽象化

**実装例（Controller）:**
```python
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

class CreateUserRequest(BaseModel):
    """ユーザー作成リクエスト"""
    email: str
    name: str

class UserResponse(BaseModel):
    """ユーザーレスポンス"""
    id: str
    email: str
    name: str
    is_active: bool

class UserController:
    """ユーザーコントローラー"""

    def __init__(self, create_user_use_case: CreateUserUseCase):
        self._create_user_use_case = create_user_use_case

    def create_user(self, request: CreateUserRequest) -> UserResponse:
        """ユーザー作成エンドポイント"""
        try:
            user = self._create_user_use_case.execute(
                email=request.email,
                name=request.name
            )
            return UserResponse(
                id=user.id,
                email=user.email,
                name=user.name,
                is_active=user.is_active
            )
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
```

### レイヤー4: Frameworks & Drivers（フレームワーク・ドライバ層）
**責務:** 技術的な詳細の実装

**含まれるもの:**
- Webフレームワーク（FastAPI, Django等）
- データベース（PostgreSQL, MongoDB等）
- 外部ライブラリ

**実装例（Repository実装）:**
```python
from sqlalchemy.orm import Session
from typing import Optional

class SQLAlchemyUserRepository(UserRepository):
    """SQLAlchemyを使用したユーザーリポジトリ実装"""

    def __init__(self, session: Session):
        self._session = session

    def save(self, user: User) -> None:
        """ユーザーを保存"""
        user_model = UserModel(
            id=user.id,
            email=user.email,
            name=user.name,
            created_at=user.created_at,
            is_active=user.is_active
        )
        self._session.add(user_model)
        self._session.commit()

    def find_by_id(self, user_id: str) -> Optional[User]:
        """IDでユーザーを検索"""
        user_model = self._session.query(UserModel).filter_by(id=user_id).first()
        if not user_model:
            return None
        return self._to_entity(user_model)

    def find_by_email(self, email: str) -> Optional[User]:
        """メールアドレスでユーザーを検索"""
        user_model = self._session.query(UserModel).filter_by(email=email).first()
        if not user_model:
            return None
        return self._to_entity(user_model)

    @staticmethod
    def _to_entity(model: UserModel) -> User:
        """モデルをエンティティに変換"""
        return User(
            id=model.id,
            email=model.email,
            name=model.name,
            created_at=model.created_at,
            is_active=model.is_active
        )
```

---

## 他のアーキテクチャとの比較

### Onion Architecture との比較

**共通点:**
- 同心円状のレイヤー構造
- 依存性の方向が内側向き
- ドメインロジックの保護

**相違点:**

| 観点 | Clean Architecture | Onion Architecture |
|-----|-------------------|-------------------|
| レイヤー数 | 4層（明確に定義） | より柔軟（3-5層） |
| インフラ層の位置 | 最外層 | 最外層 |
| ユースケース層 | 明示的に存在 | Application Services層 |
| 提唱者 | Robert C. Martin | Jeffrey Palermo |
| 強調点 | ビジネスルールの独立性 | ドメインモデルの中心性 |

**Onion Architectureの構造:**
```
┌─────────────────────────────┐
│   Infrastructure (外層)      │
├─────────────────────────────┤
│   Application Services       │
├─────────────────────────────┤
│   Domain Services            │
├─────────────────────────────┤
│   Domain Model (中心)        │
└─────────────────────────────┘
```

### Hexagonal Architecture (Ports & Adapters) との比較

**共通点:**
- ビジネスロジックの独立性
- インターフェース（ポート）を通じた外部との通信
- テスタビリティの重視

**相違点:**

| 観点 | Clean Architecture | Hexagonal Architecture |
|-----|-------------------|----------------------|
| 構造 | 同心円状の層 | 六角形の中心とアダプター |
| 概念 | レイヤーと依存性の方向 | ポート（インターフェース）とアダプター（実装） |
| 提唱者 | Robert C. Martin | Alistair Cockburn |
| 焦点 | レイヤー間の依存関係 | ビジネスロジックと外部システムの分離 |

**Hexagonal Architectureの構造:**
```
        ┌─────────────┐
        │  Adapter    │
        │  (Web UI)   │
        └──────┬──────┘
               │
     ┌─────────▼─────────┐
     │                   │
     │   Port (Input)    │
     │                   │
     │  ┌─────────────┐  │
     │  │   Domain    │  │
     │  │   Logic     │  │
     │  └─────────────┘  │
     │                   │
     │  Port (Output)    │
     │                   │
     └─────────┬─────────┘
               │
        ┌──────▼──────┐
        │  Adapter    │
        │  (Database) │
        └─────────────┘
```

### 3つのアーキテクチャの統合的な理解

実際には、これらのアーキテクチャは相補的であり、同じ原則を異なる視点から表現しています:

1. **Clean Architecture**: レイヤーと依存性の方向を強調
2. **Onion Architecture**: ドメインモデルを中心に置くことを強調
3. **Hexagonal Architecture**: ビジネスロジックと外部システムの分離を強調

**実装時の統合:**
```python
# Hexagonalの「Port」概念
class UserRepository(ABC):  # Port (Output)
    @abstractmethod
    def save(self, user: User) -> None:
        pass

# Hexagonalの「Adapter」概念
class SQLUserRepository(UserRepository):  # Adapter
    pass

# Clean Architectureの「Use Case」概念
class CreateUserUseCase:  # Application Business Rules
    def __init__(self, user_repository: UserRepository):
        self._repository = user_repository

# Onion Architectureの「Domain Model」概念
class User:  # Domain Model (中心)
    pass
```

---

## 実践的な実装ガイド

### ディレクトリ構造の推奨

```
project/
├── src/
│   ├── domain/              # Enterprise Business Rules
│   │   ├── entities/        # エンティティ
│   │   └── value_objects/   # 値オブジェクト
│   ├── application/         # Application Business Rules
│   │   ├── use_cases/       # ユースケース
│   │   └── interfaces/      # リポジトリインターフェース
│   ├── infrastructure/      # Frameworks & Drivers
│   │   ├── database/        # データベース実装
│   │   ├── repositories/    # リポジトリ実装
│   │   └── external/        # 外部サービス
│   └── presentation/        # Interface Adapters
│       ├── api/             # API Controllers
│       ├── schemas/         # DTOs
│       └── di/              # 依存性注入
├── tests/
│   ├── unit/                # 単体テスト
│   ├── integration/         # 統合テスト
│   └── e2e/                 # E2Eテスト
└── docs/                    # ドキュメント
```

### 実装の順序

1. **Domain層の設計と実装**
   - エンティティの定義
   - ビジネスルールの実装

2. **Application層の設計と実装**
   - ユースケースの定義
   - リポジトリインターフェースの定義

3. **Infrastructure層の実装**
   - リポジトリの具体的実装
   - データベース接続

4. **Presentation層の実装**
   - コントローラーの実装
   - DTOの定義

5. **依存性注入の設定**
   - DIコンテナの設定

6. **テストの実装**
   - 単体テスト
   - 統合テスト

### ベストプラクティス

1. **依存性の方向を守る**
   - 常に外側から内側への依存
   - インターフェースを使用して依存性を逆転

2. **エンティティにビジネスロジックを集約**
   - アネミックドメインモデルを避ける
   - データと振る舞いを一緒に配置

3. **ユースケースは単一責任**
   - 1つのユースケース = 1つの責務
   - 小さく保つ

4. **DTOで境界を明確に**
   - エンティティを直接公開しない
   - レイヤー間でデータ構造を変換

5. **テストファーストで開発**
   - ユースケースの単体テストから始める
   - モックを活用

### アンチパターンと注意点

❌ **避けるべきパターン:**

1. **レイヤー違反**
```python
# 悪い例: ドメイン層がインフラ層に依存
class User:
    def save_to_database(self):
        # データベース操作を直接実装
        db.session.add(self)  # NG!
```

2. **アネミックドメインモデル**
```python
# 悪い例: ロジックのないデータクラス
class User:
    id: str
    email: str
    name: str
    # メソッドなし
```

3. **太ったコントローラー**
```python
# 悪い例: コントローラーにビジネスロジック
def create_user(request):
    if User.query.filter_by(email=request.email).first():
        raise ValueError("Already exists")  # NG!
```

✅ **正しいパターン:**

1. **依存性注入を使用**
```python
class CreateUserUseCase:
    def __init__(self, repository: UserRepository):
        self._repository = repository
```

2. **リッチドメインモデル**
```python
class User:
    def change_email(self, new_email: str) -> None:
        # バリデーションとビジネスルール
        if not self._is_valid_email(new_email):
            raise ValueError("Invalid email")
        self.email = new_email
```

3. **薄いコントローラー**
```python
def create_user(request, use_case: CreateUserUseCase):
    # ユースケースに委譲
    return use_case.execute(request.email, request.name)
```

---

## まとめ

Clean Architectureは、以下を実現するための強力なアーキテクチャパターンです:

- ✅ ビジネスロジックの保護と独立性
- ✅ 高いテスタビリティ
- ✅ フレームワークやデータベースからの独立
- ✅ 保守性と拡張性の向上
- ✅ チーム開発の効率化

Onion ArchitectureやHexagonal Architectureと共通する原則を持ちながら、レイヤー構造と依存性の方向を明確に定義することで、実装しやすく理解しやすいアーキテクチャとなっています。
