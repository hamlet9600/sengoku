# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Library name: mente.pl
#	Description:
#		管理機能の共通処理のためのライブラリ
#	Dependency: cookie.pl
#	            filerw.pl
#	            message.pl
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/05/06		1.00.0000		新規作成
#
# ---------------------------------------------------------


# --- --- --- サブルーチン

# --- CheckValid
# --- 共通チェックを行う
#
# 引数: メソッドチェックフラグ
# 返値: なし

sub CheckValid
{
	# 引数の取得
	$mcflg = $_[0];

	# メソッドチェック
	if($mcflg){
		if( $ENV{'REQUEST_METHOD'} ne 'POST' ){
			# POST（フォームからの入力）でない場合
			&ShowError(104, 'index.cgi');
		}
	}

	# セッションクッキー/管理パスワードのチェック
	my $ref = &ReadSessionCookie;
	my %cookie = %$ref;
	my @admps = &ReadFile('dat/admpass.cgi');
	if($#admps < 0){
		# 未設定
		#（未設定とわかると他人に勝手に設定される恐れが
		#  あるため、パスワード不一致エラーを出す）
		&ShowError('002', 'index.cgi');
	}
	if($admps[0] ne $cookie{'EncdAdmPass'}){
		# 不一致
		&ShowError('002', 'index.cgi');
	}
}


1;

