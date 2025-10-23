#! /usr/local/bin/perl

# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Program name: newpass.cgi
#	Description:
#		管理パスワード変更のためのプログラム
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
require 'cookie.pl';
require 'message.pl';
require 'mente.pl';
require 'userreg.pl';

# --- --- --- メインルーチン

# フォームデータの取得
&ReadParse(*inpt);

# 共通チェック
&CheckValid(1);

# 再登録実行
@dat = (&EncryptPass($inpt{'newpw1'}));
&WriteFile('dat/admpass.cgi', \@dat);

# メッセージ出力
$mssg = "<p>管理パスワードを変更しました。<\/p>";
&ShowMessage('管理パスワード変更完了', $mssg, 'index.cgi');

exit;
