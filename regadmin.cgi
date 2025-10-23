#! /usr/local/bin/perl

# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Program name: regadmin.cgi
#	Description:
#		管理者パスワード設定のためのプログラム
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/05/06		1.00.0000		新規作成
#
# ---------------------------------------------------------

# --- --- --- Perl バージョン要求
require 5.004;

# --- --- --- ライブラリパス
use lib 'lib';

# --- --- --- インクルード
require 'cgi-lib.pl';
require 'filerw.pl';
require 'userreg.pl';
require 'message.pl';

# --- --- --- メインルーチン

# フォームデータの取得
&ReadParse(*inpt);

# メソッドチェック
if( $ENV{'REQUEST_METHOD'} ne 'POST' ){
	# POST（フォームからの入力）でない場合
	&ShowError(104, 'admin.cgi');
}

# 既存チェック
@chk = &ReadFile('dat/admpass.cgi');
if($#chk >= 0){
	# 設定済
	&ShowError('001', 'index.cgi');
}

# 書き込み
@dat = (&EncryptPass($inpt{'pw1'}));
&WriteFile('dat/admpass.cgi', \@dat);

# メッセージ表示
$msg = <<'__MESSAGE__';
<p>管理パスワードの設定が完了しました。</p>
<p>管理画面を利用するために<em>必ず</em>必要になりますので忘れないように注意してください。</p>
<p>変更は管理画面で行うことができます。</p>
<p><tt>admin.cgi</tt>と<tt>regadmin.cgi</tt>はもう必要ありませんので削除してかまいません。</p>
__MESSAGE__
&ShowMessage('管理パスワード設定完了',$msg,'index.cgi');

exit;
